"""
AI провайдер для OpenRouter API.
Поддерживает автовыбор модели и работу с множеством LLM.
"""

import aiohttp
from typing import Optional

from .base import (
    AIBaseProvider,
    AIRequest,
    AIResponse,
    AIProviderError,
    logger
)


class OpenRouterProvider(AIBaseProvider):
    """
    Провайдер для OpenRouter API.
    Документация: https://openrouter.ai/docs

    Особенности:
    - Автовыбор лучшей доступной бесплатной модели
    - Поддержка множества LLM
    - Отслеживание использования
    - Автоматическое переключение при проблемах с моделью
    """

    # Полный URL для API
    DEFAULT_URL = "https://openrouter.ai/api/v1/chat/completions"
    DEFAULT_MODEL = "auto"  # Автовыбор модели

    # Список рекомендуемых бесплатных моделей (по приоритету)
    # Будет выбрана первая доступная из списка
    DEFAULT_RECOMMENDED_MODELS = [
        "openrouter/auto",  # Автоматически выбирает лучшую доступную модель
        "google/gemini-2.0-flash-exp:free",
        "meta-llama/llama-3.2-11b-vision-instruct:free",
        "qwen/qwen-2-vl-72b-instruct:free",
    ]

    # Максимальное количество попыток при ошибках
    MAX_RETRIES = 3

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        auto_select: bool = True,
        **kwargs
    ):
        # Используем полный URL для чата по умолчанию
        default_url = "https://openrouter.ai/api/v1/chat/completions"

        super().__init__(
            api_key=api_key,
            base_url=base_url if base_url else default_url,
            model=model or self.DEFAULT_MODEL,
            auto_select=auto_select,
            **kwargs
        )

        if not self.api_key:
            raise AIProviderError(
                "API ключ OpenRouter обязателен", "openrouter")

        self.auto_select = auto_select
        self._available_models: Optional[list] = None
        # Используем копию списка рекомендуемых моделей для экземпляра
        self._recommended_models = self.DEFAULT_RECOMMENDED_MODELS.copy()
        # Счетчик retry для предотвращения бесконечного цикла
        self._retry_count = 0

    def _reset_retry_count(self):
        """Сбрасывает счетчик попыток"""
        self._retry_count = 0

    async def generate(self, request: AIRequest) -> AIResponse:
        """Отправляет запрос к OpenRouter API"""
        self._log_request(request)

        # Определяем модель
        model = await self._get_model()

        # Отладочная информация
        logger.info(f"OpenRouter request URL: {self.base_url}")
        logger.info(
            f"OpenRouter API key configured: {'Yes' if self.api_key else 'No'}")
        logger.info(f"OpenRouter model: {model}")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://deepbuddy.telegram.bot",
            "X-Title": "DeepBuddy Telegram Bot"
        }

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_message}
            ],
            "temperature": request.temperature,
            "max_tokens": request.max_tokens
        }

        # Используем base_url напрямую (полный URL уже содержит /chat/completions)
        request_url = self.base_url or self.DEFAULT_URL or self.DEFAULT_URL

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    request_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=120)
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()

                        # Проверяем на ошибку "model not found" или недоступности
                        if "model" in error_text.lower() and "not found" in error_text.lower():
                            logger.warning(
                                f"Model {model} not found, trying next...")
                            if self.auto_select:
                                await self._remove_model_from_preferences(model)
                                self._retry_count += 1
                                return await self.generate(request)

                        # Проверяем на ошибку "no endpoints found"
                        if "no endpoints found" in error_text.lower():
                            logger.warning(
                                f"No endpoints for model {model}, trying next...")
                            if self.auto_select:
                                await self._remove_model_from_preferences(model)
                                self._retry_count += 1
                                return await self.generate(request)

                        # Проверяем на ошибку rate limit (429)
                        if response.status == 429 or "rate limit" in error_text.lower():
                            logger.warning(
                                f"Rate limit for model {model}, trying next...")
                            if self.auto_select:
                                await self._remove_model_from_preferences(model)
                                self._retry_count += 1
                                return await self.generate(request)

                        # Проверяем на ошибку 503 (сервис недоступен)
                        if response.status == 503 or "unavailable" in error_text.lower():
                            logger.warning(
                                f"Service unavailable for model {model}, trying next...")
                            if self.auto_select:
                                await self._remove_model_from_preferences(model)
                                self._retry_count += 1
                                return await self.generate(request)

                        # Проверяем на ошибку отсутствия кредитов
                        if "credit" in error_text.lower() or "insufficient" in error_text.lower():
                            logger.error("No credits or insufficient funds")
                            self._reset_retry_count()
                            raise AIProviderError(
                                "No API credits. Please add credits to your OpenRouter account.",
                                "openrouter",
                                response.status
                            )

                        # Проверяем на ошибку аутентификации
                        if "401" in error_text or "authentication" in error_text.lower() or "user not found" in error_text.lower():
                            logger.error("Invalid API key or user not found")
                            self._reset_retry_count()
                            raise AIProviderError(
                                "Invalid API key. Please check your OpenRouter API key in .env file and regenerate it in your OpenRouter account settings.",
                                "openrouter",
                                response.status
                            )

                        logger.error(f"OpenRouter API error: {error_text}")
                        self._reset_retry_count()
                        raise AIProviderError(
                            f"API error: {error_text[:200]}",
                            "openrouter",
                            response.status
                        )

                    data = await response.json()

                    if "choices" not in data or not data["choices"]:
                        self._reset_retry_count()
                        raise AIProviderError(
                            "Пустой ответ от API", "openrouter")

                    content = data["choices"][0]["message"]["content"]

                    # Получаем информацию об использовании
                    usage = None
                    if "usage" in data:
                        usage = {
                            "prompt_tokens": data["usage"].get("prompt_tokens", 0),
                            "completion_tokens": data["usage"].get("completion_tokens", 0),
                            "total_tokens": data["usage"].get("total_tokens", 0)
                        }

                    response_obj = AIResponse(
                        content=content,
                        model=data.get("model", model),
                        usage=usage,
                        raw_response=data
                    )

                    # Успешный ответ - сбрасываем счетчик
                    self._reset_retry_count()
                    self._log_response(response_obj)
                    return response_obj

        except aiohttp.ClientError as e:
            logger.error(f"Network error calling OpenRouter: {e}")
            # При ошибке сети пробуем следующую модель
            if self.auto_select and self._retry_count < self.MAX_RETRIES:
                await self._remove_model_from_preferences(model)
                self._retry_count += 1
                logger.warning(
                    f"Network error, retrying with next model ({self._retry_count}/{self.MAX_RETRIES})")
                return await self.generate(request)
            self._reset_retry_count()
            raise AIProviderError(f"Ошибка сети: {str(e)}", "openrouter")
        except AIProviderError:
            raise
        except Exception as e:
            logger.exception(f"Unexpected error in OpenRouter provider: {e}")
            # При любой ошибке пробуем следующую модель
            if self.auto_select and self._retry_count < self.MAX_RETRIES:
                await self._remove_model_from_preferences(model)
                self._retry_count += 1
                logger.warning(
                    f"Unexpected error, retrying with next model ({self._retry_count}/{self.MAX_RETRIES})")
                return await self.generate(request)
            self._reset_retry_count()
            raise AIProviderError(
                f"Неожиданная ошибка: {str(e)}", "openrouter")

    async def _get_model(self) -> str:
        """Определяет модель для использования"""
        # Если модель уже выбрана - используем её
        if hasattr(self, '_selected_model') and self._selected_model:
            return self._selected_model

        # Пробуем получить доступные модели
        available = await self._get_available_models()

        if available:
            # Выбираем первую доступную из рекомендованных
            for model in self._recommended_models:
                if model in available:
                    self._selected_model = model
                    logger.info(f"Выбрана модель: {model}")
                    return model

            # Иначе берем первую доступную
            self._selected_model = available[0]
            logger.info(f"Выбрана модель: {self._selected_model}")
            return self._selected_model

        # Fallback: используем первую модель из списка рекомендованных
        if self._recommended_models:
            self._selected_model = self._recommended_models[0]
            logger.warning(
                f"Using default model (no models list): {self._selected_model}")
            return self._selected_model

        # Если совсем ничего нет - используем автовыбор
        self._selected_model = "openrouter/auto"
        logger.warning(
            f"Using auto model: {self._selected_model}")
        return self._selected_model

    async def _get_available_models(self) -> list:
        """Получает список доступных моделей"""
        if self._available_models:
            return self._available_models

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }

            # Используем правильный URL для получения списка моделей
            models_url = "https://openrouter.ai/api/v1/models"

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    models_url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        models = [m.get("id") for m in data.get("data", [])]
                        self._available_models = models
                        logger.info(
                            f"Загружено {len(models)} моделей из OpenRouter")
                        return models

        except Exception as e:
            logger.warning(f"Не удалось получить список моделей: {e}")

        return []

    async def _remove_model_from_preferences(self, model: str):
        """Удаляет модель из списка предпочтений и сбрасывает выбор"""
        if model in self._recommended_models:
            self._recommended_models.remove(model)
            logger.info(f"Модель {model} удалена из списка предпочтений")
        # Сбрасываем выбранную модель для повторной попытки
        self._selected_model = None

    def supports_streaming(self) -> bool:
        """OpenRouter поддерживает стриминг"""
        return True

    async def list_models(self) -> list:
        """Возвращает список доступных моделей"""
        return await self._get_available_models()


class OpenRouterProviderFactory:
    """Фабрика для создания OpenRouter провайдера с автовыбором"""

    @staticmethod
    def create_with_auto_select(api_key: str, **kwargs) -> OpenRouterProvider:
        """Создает провайдер с автовыбором модели"""
        return OpenRouterProvider(
            api_key=api_key,
            model="auto",
            auto_select=True,
            **kwargs
        )

    @staticmethod
    def create_with_model(api_key: str, model: str) -> OpenRouterProvider:
        """Создает провайдер с конкретной моделью"""
        return OpenRouterProvider(
            api_key=api_key,
            model=model,
            auto_select=False
        )
