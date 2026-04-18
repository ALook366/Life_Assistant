"""
Orchestrator - центральный сервис-координатор DeepBuddy.
Управляет Use Cases и координирует взаимодействие с AI.
"""

from typing import Dict, Optional, Type
from dataclasses import dataclass
import logging

from infrastructure.ai_providers import AIBaseProvider, AIFactory, AIProviderError
from infrastructure.logging_service import ServiceLogger
from config import get_config, AIProviderConfig

from .use_cases import (
    BaseUseCase,
    UseCaseResult,
    SummaryUseCase,
    ShoppingUseCase,
    PlannerUseCase,
    CommunicationUseCase
)


logger = logging.getLogger(__name__)


@dataclass
class ServiceInfo:
    """Информация о доступной услуге"""

    def __init__(
        self,
        key: str,
        name: str,
        input_prompt: str,
        use_case_class: Type[BaseUseCase],
        description: str = ""
    ):
        self.key = key
        self.name = name
        self.input_prompt = input_prompt
        self.use_case_class = use_case_class
        self.description = description


class Orchestrator:
    """
    Главный Orchestrator (сервис-координатор).

    Responsibilities:
    - Управление доступными услугами
    - Делегирование запросов к Use Cases
    - Обработка ошибок AI
    - Логирование
    """

    def __init__(self, ai_provider: Optional[AIBaseProvider] = None):
        """
        Инициализация Orchestrator.

        Args:
            ai_provider: AI провайдер (если передан, используем его; иначе создаем из конфига)
        """
        self.logger = ServiceLogger("orchestrator")
        self._services: Dict[str, ServiceInfo] = {}
        self._ai_provider: Optional[AIBaseProvider] = None

        # Регистрируем доступные услуги
        self._register_services()

        # Инициализируем AI провайдер
        if ai_provider:
            self._ai_provider = ai_provider
        else:
            self._init_ai_provider()

        self.logger.info(
            f"Orchestrator инициализирован с {len(self._services)} услугами")

    def _register_services(self):
        """Регистрирует все доступные услуги"""
        self._services = {
            "summary": ServiceInfo(
                key="summary",
                name="[1] Summarize Text",
                input_prompt="Send text to analyze:",
                use_case_class=SummaryUseCase,
                description="Quick summary"
            ),
            "shopping": ServiceInfo(
                key="shopping",
                name="[2] Should I Buy?",
                input_prompt="Enter product name:",
                use_case_class=ShoppingUseCase,
                description="Product analysis"
            ),
            "planner": ServiceInfo(
                key="planner",
                name="[3] Action Plan",
                input_prompt="Describe your task:",
                use_case_class=PlannerUseCase,
                description="Task breakdown"
            ),
            "communication": ServiceInfo(
                key="communication",
                name="[4] How to Say?",
                input_prompt="Describe situation:",
                use_case_class=CommunicationUseCase,
                description="Conversation help"
            )
        }

    def _init_ai_provider(self):
        """Инициализирует AI провайдер из конфигурации"""
        try:
            config = get_config()
            ai_config = config.ai_provider

            # Создаем провайдер
            create_kwargs = {
                "api_key": ai_config.api_key,
                "base_url": ai_config.base_url,
                "model": ai_config.model
            }

            # Добавляем auto_select для openrouter
            if ai_config.provider_type == "openrouter":
                create_kwargs["auto_select"] = ai_config.auto_select

            self._ai_provider = AIFactory.create(
                provider_type=ai_config.provider_type,
                **create_kwargs
            )

            self.logger.info(
                f"AI provider: {ai_config.provider_type} (model: {ai_config.model})")

        except Exception as e:
            self.logger.error(f"Error initializing AI provider: {e}")
            self.logger.warning(
                "Bot will continue without AI functionality. Please check your API key.")
            # Не создаем mock провайдер - просто логируем ошибку
            self._ai_provider = None

    async def process_request(
        self,
        service_key: str,
        user_input: str,
        **kwargs
    ) -> UseCaseResult:
        """
        Обрабатывает запрос пользователя.

        Args:
            service_key: Ключ услуги
            user_input: Ввод пользователя
            **kwargs: Дополнительные параметры

        Returns:
            UseCaseResult с результатом
        """
        # Проверка доступности услуги
        if service_key not in self._services:
            return UseCaseResult(
                success=False,
                error=f"Услуга '{service_key}' не найдена"
            )

        service = self._services[service_key]

        self.logger.info(f"Обработка запроса: {service.name}")

        try:
            # Создаем Use Case
            use_case = service.use_case_class(self._ai_provider)

            # Выполняем (передаем kwargs)
            result = await use_case.execute(user_input, **kwargs)

            if result.success:
                self.logger.info(f"Успешно обработано: {service.name}")
            else:
                self.logger.error(f"Ошибка: {result.error}")

            return result

        except AIProviderError as e:
            self.logger.error(f"Ошибка AI провайдера: {e}")
            return UseCaseResult(
                success=False,
                error=f"Ошибка API: {str(e)}"
            )
        except Exception as e:
            self.logger.exception(f"Неожиданная ошибка: {e}")
            return UseCaseResult(
                success=False,
                error=f"Произошла ошибка: {str(e)}"
            )

    def get_service_info(self, service_key: str) -> Optional[ServiceInfo]:
        """Возвращает информацию об услуге"""
        return self._services.get(service_key)

    def get_all_services(self) -> Dict[str, ServiceInfo]:
        """Возвращает все доступные услуги"""
        return self._services.copy()

    def get_menu_items(self) -> list:
        """Возвращает пункты меню для клавиатуры"""
        return [service.name for service in self._services.values()]

    def get_service_key_by_name(self, name: str) -> Optional[str]:
        """Возвращает ключ услуги по названию"""
        for key, service in self._services.items():
            if service.name == name:
                return key
        return None

    async def health_check(self) -> bool:
        """
        Проверяет работоспособность AI провайдера.

        Returns:
            True если провайдер работает
        """
        if self._ai_provider is None:
            self.logger.warning(
                "Health check skipped: AI provider not configured")
            return False
        try:
            from infrastructure.ai_providers import AIRequest
            test_request = AIRequest(
                system_prompt="Ты - тестовый бот. Ответь 'OK'.",
                user_message="test",
                temperature=0.1,
                max_tokens=10
            )
            response = await self._ai_provider.generate(test_request)
            return "ok" in response.content.lower()
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False

    @property
    def ai_provider(self) -> Optional[AIBaseProvider]:
        """Возвращает текущий AI провайдер"""
        return self._ai_provider

    @property
    def provider_type(self) -> str:
        """Возвращает тип AI провайдера"""
        if self._ai_provider is None:
            return "Not configured"
        return self._ai_provider.__class__.__name__


# Глобальный экземпляр (singleton)
_orchestrator: Optional[Orchestrator] = None


def get_orchestrator() -> Orchestrator:
    """Возвращает глобальный экземпляр Orchestrator"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = Orchestrator()
    return _orchestrator


def reset_orchestrator():
    """Сбрасывает глобальный экземпляр (для тестирования)"""
    global _orchestrator
    _orchestrator = None
