import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def get_llm():
    return ChatGroq(
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        ),
        temperature=0
    )


if __name__ == "__main__":
    llm = get_llm()

    response = llm.invoke(
        "Introduce yourself as ShopSmart support."
    )

    print(response.content)