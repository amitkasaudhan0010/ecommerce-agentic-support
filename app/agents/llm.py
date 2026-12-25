import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is required to use the Groq chat model."
        )

    return ChatGroq(
        model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        ),
        temperature=0,
        api_key=api_key
    )


if __name__ == "__main__":
    llm = get_llm()

    response = llm.invoke(
        "Introduce yourself as ShopSmart support."
    )

    print(response.content)