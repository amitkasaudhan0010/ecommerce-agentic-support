
from fastapi import APIRouter, HTTPException

from app.api.schemas import ChatRequest, ChatResponse
from app.agents.shopsmart_graph import build_graph


router = APIRouter()

# Build the graph once when the API module loads.
# Do not rebuild it for every customer message.
graph = build_graph()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    # DEMO ONLY:
    # In production, customer_id must come from an
    # authenticated backend session or verified token.
    customer_id = request.customer_id

    # Scope the thread identifier to the customer.
    thread_id = f"{customer_id}:{request.conversation_id}"

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 15,
    }

    try:
        result = graph.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": request.message,
                    }
                ],
                "customer_id": customer_id,
            },
            config,
        )

        answer = result["messages"][-1].content

        return ChatResponse(
            conversation_id=request.conversation_id,
            answer=answer,
        )

    except Exception as error:
        # Log the real exception securely in production.
        print(f"Agent execution error: {error}")

        raise HTTPException(
            status_code=500,
            detail="The support agent could not process your request.",
        )
