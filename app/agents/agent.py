from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)

from app.agents.llm import get_llm
from app.agents.prompts import SYSTEM_PROMPT

from app.tools.knowledge_tool import (
    search_knowledge_base
)

from app.tools.order_tools import (
    get_order_details,
    track_shipment
)


tools = [
    search_knowledge_base,
    get_order_details,
    track_shipment
]

tool_map = {
    tool.name: tool for tool in tools
}

llm = get_llm().bind_tools(tools)


def run_agent(
    question: str,
    customer_id: str,
    max_steps: int = 5
):

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"Authenticated demo customer ID: "
                f"{customer_id}\n"
                f"Customer message: {question}"
            )
        )
    ]

    for step in range(max_steps):

        response = llm.invoke(messages)

        messages.append(response)

        if not response.tool_calls:
            return response.content

        for call in response.tool_calls:

            tool_name = call["name"]
            arguments = call["args"]

            # Demo-only identity enforcement.
            # Do not trust a customer ID selected by the LLM.
            if tool_name in {
                "get_order_details",
                "track_shipment"
            }:
                arguments = {
                    **arguments,
                    "customer_id": customer_id
                }

            selected_tool = tool_map.get(tool_name)

            if selected_tool is None:
                result = "Unknown tool."
            else:
                try:
                    result = selected_tool.invoke(arguments)
                except Exception:
                    result = "Tool execution failed."

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call["id"]
                )
            )

    return "Maximum agent iterations reached."


if __name__ == "__main__":
    customer_question = (
        "Where is my order ORD-1001?"
    )

    answer = run_agent(
        question=customer_question,
        customer_id="CUST-001"
    )

    print("\nCUSTOMER SUPPORT RESPONSE")
    print(answer)