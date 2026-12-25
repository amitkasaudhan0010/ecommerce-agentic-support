from pathlib import Path

from langchain_community.document_loaders import (
    TextLoader
)
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)
from langchain_chroma import Chroma

from app.rag.embeddings import COLLECTION_NAME, get_embeddings

DOCUMENT_DIR = Path("data/documents")
VECTOR_DIR = "chroma_db"


def load_documents():
    documents = []

    for file_path in DOCUMENT_DIR.glob("*.txt"):
        loader = TextLoader(
            str(file_path),
            encoding="utf-8"
        )
        documents.extend(loader.load())

    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    return splitter.split_documents(documents)


def store_documents(chunks):
    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTOR_DIR,
        collection_name=COLLECTION_NAME
    )

    return vector_store


if __name__ == "__main__":
    documents = load_documents()
    chunks = split_documents(documents)
    store_documents(chunks)

    print(f"Loaded {len(documents)} documents")
    print(f"Created {len(chunks)} chunks")
    print("Knowledge base created successfully")