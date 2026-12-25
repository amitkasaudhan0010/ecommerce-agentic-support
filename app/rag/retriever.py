from langchain_chroma import Chroma

from app.rag.embeddings import COLLECTION_NAME, get_embeddings


def get_retriever():
    vector_store = Chroma(
        persist_directory="chroma_db",
        embedding_function=get_embeddings(),
        collection_name=COLLECTION_NAME
    )

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )


if __name__ == "__main__":
    retriever = get_retriever()

    results = retriever.invoke(
        "How many days do I have to return a product?"
    )

    for doc in results:
        print(doc.page_content)
        print("Source:", doc.metadata.get("source"))
        print("---")