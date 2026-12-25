
import json
from pathlib import Path

from app.agents.shopsmart_graph import build_graph


def load_cases():
    path = Path("data/sample_data/evaluation_cases.json")

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def test_evaluation_dataset_exists():
    cases = load_cases()

    assert len(cases) >= 5

    for case in cases:
        assert "question" in case
        assert "expected_tool" in case
        assert "expected_behavior" in case


def test_agent_asks_for_missing_order_id():
    graph = build_graph()

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Where is my order?",
                }
            ],
            "customer_id": "CUST-001",
        },
        {
            "configurable": {
                "thread_id": "eval-missing-order-001",
            },
            "recursion_limit": 15,
        },
    )

    final_message = result["messages"][-1]

    assert final_message.content
    assert "order" in final_message.content.lower()
