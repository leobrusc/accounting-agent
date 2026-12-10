from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from ..config import DEFAULT_MODEL


def create_llm(model_name: str | None = None) -> ChatOpenAI:
    """Cria o cliente LangChain com segredo exclusivamente em variável de ambiente."""
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "OPENAI_API_KEY não definida. Configure a variável de ambiente ou o segredo do Colab."
        )
    return ChatOpenAI(
        model=model_name or os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
        api_key=api_key,
        reasoning_effort="none",
    )
