"""
Базовый класс для AI провайдеров (Паттерн Strategy/Adapter).
Определяет интерфейс для взаимодействия с различными LLM.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import logging


logger = logging.getLogger(__name__)


@dataclass
class AIRequest:
    """Запрос к AI модели"""
    system_prompt: str
    user_message: str
    temperature: float = 0.5
    max_tokens: int = 2000


@dataclass
class AIResponse:
    """Ответ от AI модели"""
    content: str
    model: str
    usage: Optional[Dict[str, int]] = None
    raw_response: Optional[Dict[str, Any]] = None


class AIBaseProvider(ABC):
    """
    Абстрактный базовый класс для всех AI провайдеров.
    Реализует паттерн Strategy для возможности подмены AI модели.
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "default",
        **kwargs
    ):
        """
        Инициализация провайдера.
        
        Args:
            api_key: API ключ для аутентификации
            base_url: Базовый URL API
            model: Имя модели
            **kwargs: Дополнительные параметры
        """
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.extra_params = kwargs
        
        logger.info(f"Инициализирован AI провайдер: {self.__class__.__name__} (модель: {model})")
    
    @abstractmethod
    async def generate(self, request: AIRequest) -> AIResponse:
        """
        Основной метод для генерации ответа.
        
        Args:
            request: Объект запроса с промптом и параметрами
            
        Returns:
            AIResponse: Ответ от модели
            
        Raises:
            AIProviderError: При ошибке генерации
        """
        pass
    
    @abstractmethod
    def supports_streaming(self) -> bool:
        """Возвращает True если провайдер поддерживает стриминг"""
        return False
    
    def _log_request(self, request: AIRequest):
        """Логирование запроса (без чувствительных данных)"""
        if logger.isEnabledFor(logging.DEBUG):
            preview = request.user_message[:100] + "..." if len(request.user_message) > 100 else request.user_message
            logger.debug(f"Запрос к {self.__class__.__name__}: {preview}")
    
    def _log_response(self, response: AIResponse):
        """Логирование ответа"""
        preview = response.content[:100] + "..." if len(response.content) > 100 else response.content
        logger.info(f"Ответ от {response.model}: {preview}")


class AIProviderError(Exception):
    """Исключение для ошибок AI провайдера"""
    
    def __init__(self, message: str, provider: str = "unknown", status_code: int = 0):
        self.message = message
        self.provider = provider
        self.status_code = status_code
        super().__init__(f"[{provider}] {message} (status: {status_code})")


class AIFactory:
    """
    Фабрика для создания AI провайдеров.
    Реализует паттерн Factory для унифицированного создания провайдеров.
    """
    
    _providers = {}
    
    @classmethod
    def register(cls, name: str, provider_class: type):
        """Регистрирует новый провайдер"""
        cls._providers[name.lower()] = provider_class
        logger.info(f"Зарегистрирован AI провайдер: {name}")
    
    @classmethod
    def create(cls, provider_type: str, **kwargs) -> AIBaseProvider:
        """
        Создает экземпляр провайдера по типу.
        
        Args:
            provider_type: Тип провайдера (deepseek, openai, free и т.д.)
            **kwargs: Параметры для конструктора
            
        Returns:
            Экземпляр провайдера
            
        Raises:
            ValueError: Если тип провайдера неизвестен
        """
        provider_type = provider_type.lower()
        
        if provider_type not in cls._providers:
            available = ", ".join(cls._providers.keys())
            raise ValueError(
                f"Неизвестный провайдер: {provider_type}. "
                f"Доступные: {available}"
            )
        
        return cls._providers[provider_type](**kwargs)
    
    @classmethod
    def get_available_providers(cls) -> List[str]:
        """Возвращает список доступных провайдеров"""
        return list(cls._providers.keys())


# Регистрация провайдеров будет выполнена при импорте модулей
def register_all_providers():
    """Регистрирует все доступные провайдеры"""
    from .openrouter import OpenRouterProvider
    
    AIFactory.register("openrouter", OpenRouterProvider)
