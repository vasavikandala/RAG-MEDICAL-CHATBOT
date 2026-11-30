import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

DEFAULT_MODEL_NAME = "openai/gpt-oss-20b"


def load_llm(repo_id: str | None = None, hf_token: str | None = None, model_name: str | None = None, groq_api_key: str | None = None):
    api_key = groq_api_key or os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

    selected_model = model_name or DEFAULT_MODEL_NAME

    print("DEBUG USING LANGCHAIN GROQ MODEL:", selected_model)

    return ChatGroq(
        model=selected_model,
        api_key=api_key,
        temperature=0.3,
        max_tokens=512,
    )

        
    