"""LLM provider factory for Ideonomy LLM-enhanced synthesis."""

from enum import Enum
from typing import Any


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    FIREWORKS = "fireworks"


def get_llm(provider: str, model: str | None = None, **kwargs: Any) -> Any:
    """Return a configured LangChain chat-model instance.

    Args:
        provider: Provider key (e.g. 'openai', 'anthropic', 'fireworks').
        model: Model name to use. Defaults to provider-specific default.
        **kwargs: Additional arguments forwarded to the model constructor.

    Returns:
        A LangChain BaseChatModel instance.

    Raises:
        ImportError: If the required langchain-* package is not installed.
        ValueError: If the provider is not supported.
    """
    provider_key = provider.lower()

    if provider_key == LLMProvider.OPENAI.value:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model or "gpt-4o", **kwargs)

    if provider_key == LLMProvider.ANTHROPIC.value:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model or "claude-3-sonnet-20240229", **kwargs)

    if provider_key == LLMProvider.FIREWORKS.value:
        from langchain_openai import ChatOpenAI
        import os

        api_key = kwargs.pop("api_key", None) or os.environ.get("FIREWORKS_API_KEY")
        return ChatOpenAI(
            model=model or "accounts/fireworks/models/llama-v3p1-70b-instruct",
            base_url="https://api.fireworks.ai/inference/v1",
            api_key=api_key,
            **kwargs,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")
