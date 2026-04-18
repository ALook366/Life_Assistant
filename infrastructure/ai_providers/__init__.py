"""
Модуль AI провайдеров.
Обеспечивает унифицированный интерфейс для работы с различными LLM.
Поддерживается только OpenRouter с автовыбором модели.
"""

from .base import (
    AIBaseProvider,
    AIRequest,
    AIResponse,
    AIProviderError,
    AIFactory
)

from .openrouter import OpenRouterProvider, OpenRouterProviderFactory

# Регистрация только OpenRouter провайдера
AIFactory.register("openrouter", OpenRouterProvider)
# Алиасы для совместимости
AIFactory.register("deepseek", OpenRouterProvider)
AIFactory.register("openai", OpenRouterProvider)
AIFactory.register("anthropic", OpenRouterProvider)
AIFactory.register("ollama", OpenRouterProvider)

__all__ = [
    "AIBaseProvider",
    "AIRequest",
    "AIResponse",
    "AIProviderError",
    "AIFactory",
    "OpenRouterProvider",
    "OpenRouterProviderFactory"
]
