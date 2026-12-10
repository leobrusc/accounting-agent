from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

from ..config import DEFAULT_MODEL


def create_llm(model_name: str | None = None) -> ChatOpenRouter:
    """Cria o cliente LangChain/OpenRouter com segredo em variável de ambiente."""
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "OPENROUTER_API_KEY não definida. Configure o Secret no Google Colab "
            "ou a variável de ambiente no ambiente local."
        )
    return ChatOpenRouter(
        model=model_name or os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
        api_key=api_key,
        temperature=0,
        max_retries=1,
    )
