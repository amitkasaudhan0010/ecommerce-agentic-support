import sqlite3
from pathlib import Path

from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from app.agents.llm import get_llm


SYSTEM_PROMPT = """
You are ShopSmart's customer support assistant.

Help customers with their questions.
Use the previous conversation to understand follow-up messages.
If essential information is missing, ask the customer for it.
Never invent order, payment, or shipping information.
Be clear and concise.
"""


# Create the LLM
llm = get_llm()


# This node handles the conversation.
def chatbot(state: MessagesState):
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"]
    ]

    response = llm.invoke(messages)

    # MessagesState automatically appends new messages.
    return {"messages": [response]}


def build_graph():

    # Keep the checkpoint database in the data folder.
    Path("data").mkdir(exist_ok=True)

    connection = sqlite3.connect(
        "data/checkpoints.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)

    builder = StateGraph(MessagesState)

    builder.add_node("chatbot", chatbot)

    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)

    graph = builder.compile(
        checkpointer=checkpointer
    )

    return graph


if __name__ == "__main__":

    graph = build_graph()

    # A stable ID identifies this conversation.
    config = {
        "configurable": {
            "thread_id": "customer-conversation-001"
        }
    }

    while True:
        question = input("\nCustomer: ")

        if question.lower() in {"exit", "quit"}:
            break

        result = graph.invoke(
            {
                "messages": [
                    {"role": "user", "content": question}
                ]
            },
            config
        )

        print("\nShopSmart:", result["messages"][-1].content)

        snapshot = graph.get_state(config)

        print("\nSaved conversation:")
        for message in snapshot.values["messages"]:
            print(message.type, ":", message.content)