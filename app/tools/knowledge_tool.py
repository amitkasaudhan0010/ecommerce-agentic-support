from langchain_core.tools import tool
from app.rag.retriever import get_retriever

retriever = get_retriever()


@tool
def search_knowledge_base(query: str) -> str:
    """Search ShopSmart policies and FAQs for
    returns, refunds, shipping and cancellations.
    Use this for company policy questions.
    """

    documents = retriever.invoke(query)

    if not documents:
        return "No relevant documents found."

    results = []

    for doc in documents:
        source = doc.metadata.get(
            "source", "unknown"
        )

        results.append(
            f"Source: {source}\n"
            f"Content: {doc.page_content}"
        )

    return "\n\n".join(results)