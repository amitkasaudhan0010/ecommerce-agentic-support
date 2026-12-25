
import sqlite3
from pathlib import Path
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver

from app.tools.cancellation_tools import (
    check_cancellation_eligibility,
    cancel_order,
)


class CancellationState(TypedDict):
    order_id: str
    customer_id: str
    eligible: Optional[bool]
    reason: str
    approved: Optional[bool]
    result: str


# NODE 1: Check whether the order can be cancelled.
def check_order(state: CancellationState):

    eligibility = check_cancellation_eligibility(
        order_id=state["order_id"],
        customer_id=state["customer_id"],
    )

    return {
        "eligible": eligibility["eligible"],
        "reason": eligibility["reason"],
    }


def route_after_check(state: CancellationState):

    if state["eligible"]:
        return "approval"

    return "rejected"


# NODE 2: Pause and ask a human for approval.
def approval_node(state: CancellationState):

    decision = interrupt({
        "action": "cancel_order",
        "order_id": state["order_id"],
        "reason": state["reason"],
        "question": "Do you approve this cancellation?",
    })

    # Only an explicit boolean True counts as approval.
    approved = (
        isinstance(decision, dict)
        and decision.get("approved") is True
    )

    return {
        "approved": approved,
    }


def route_after_approval(state: CancellationState):

    if state["approved"]:
        return "execute"

    return "rejected"


# NODE 3: Execute the cancellation after approval.
def execute_cancellation(state: CancellationState):

    result = cancel_order(
        order_id=state["order_id"],
        customer_id=state["customer_id"],
    )

    return {
        "result": result["message"],
    }


# NODE 4: Explain why the request was not completed.
def reject_cancellation(state: CancellationState):

    if not state["eligible"]:
        message = (
            "Cancellation unavailable: "
            + state["reason"]
        )
    else:
        message = (
            "The cancellation was not approved. "
            "No cancellation was performed."
        )

    return {
        "result": message,
    }


def build_graph():

    Path("data").mkdir(exist_ok=True)

    connection = sqlite3.connect(
        "data/checkpoints.sqlite",
        check_same_thread=False,
    )

    checkpointer = SqliteSaver(connection)

    builder = StateGraph(CancellationState)

    builder.add_node("check", check_order)
    builder.add_node("approval", approval_node)
    builder.add_node("execute", execute_cancellation)
    builder.add_node("rejected", reject_cancellation)

    builder.add_edge(START, "check")

    builder.add_conditional_edges(
        "check",
        route_after_check,
        {
            "approval": "approval",
            "rejected": "rejected",
        },
    )

    builder.add_conditional_edges(
        "approval",
        route_after_approval,
        {
            "execute": "execute",
            "rejected": "rejected",
        },
    )

    builder.add_edge("execute", END)
    builder.add_edge("rejected", END)

    return builder.compile(
        checkpointer=checkpointer
    )


if __name__ == "__main__":

    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": "cancellation-demo-001"
        },
        "recursion_limit": 10,
    }

    # Demo identity only. Production identity must come
    # from the authenticated backend session.
    initial_state = {
        "order_id": "ORD-1002",
        "customer_id": "CUST-001",
        "eligible": None,
        "reason": "",
        "approved": None,
        "result": "",
    }

    result = graph.invoke(initial_state, config)

    if result.get("__interrupt__"):

        print("\nAPPROVAL REQUIRED")
        print(result["__interrupt__"][0].value)

        human_decision = input(
            "\nApprove cancellation? (yes/no): "
        ).strip().lower()

        approved = human_decision == "yes"

        result = graph.invoke(
            Command(
                resume={"approved": approved}
            ),
            config,
        )

    print("\nFINAL RESULT:")
    print(result["result"])
