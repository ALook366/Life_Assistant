"""
Базовый класс для Use Cases (стратегий функций бота).
Каждая функция бота реализуется как отдельный Use Case.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import logging

from infrastructure.ai_providers import AIBaseProvider, AIRequest, AIResponse
from infrastructure.logging_service import ServiceLogger


@dataclass
class UseCaseResult:
    """Результат выполнения Use Case"""
    success: bool
    content: Optional[str] = None
    error: Optional[str] = None
    model: Optional[str] = None
    usage: Optional[dict] = None


class BaseUseCase(ABC):
    """
    Базовый класс для всех Use Cases.
    Реализует паттерн Strategy - каждая функция бота имеет свой Use Case.
    """

    # Ключ сервиса (должен соответствовать ключам в меню)
    service_key: str = "base"

    # Название для отображения пользователю
    service_name: str = "Услуга"

    # Текст приглашения к вводу
    input_prompt: str = "Введите данные:"

    # System prompt по умолчанию
    default_system_prompt: str = """Твоя роль: аналитик. Контекст: пользователь обращается с вопросом  о помощи выбрав одину из услуг:
        1.найти отзывы  о товаре или услуги, в таком случаи ты должен найти источники в сети, проанализировать отзывы,
        выдать итоговую оценку товара в виде саммари с рекомендациями, выделить проблемы и сильные стороны товара или услуги, процентном соотношении неготива и позитива от пользователей, привести несколько источников. 2. Саммари текста, пользователь присылает текст или файл, ты должен проанализироать текст или файл с текстом от пользователя, выявить суть, ключевые моменты и представить саммари. 3. Пользователь задаеет вопрос и/или описывает ситуацию, ты должен выявить проблему, изучить источники в сети и на соответствующих тематике вопроса ресурсах, проанализировать опыт и предоставить пользователю вывод и короткий пошаговый план действий. Задача: Учитывая контекст, в соответствии с выбранной пользователем услугой выполнить задачу.Строго: ничего не додумавай, опирайся только на анализ реальных данных и ресурсов. Результат: 1.по услуге анализа товара ты предоставляешь структурированный отчет с заголовками: Сильные стороны, Слабые стороны, Позитив, Неготив. Далее даешь краткое саммари анализа, выводы и рекомендации. 2. По услуги саммари текста, ты приводишь структурированное саммари с выделеными заголовками и абзацами, в конце краткий вывод. 3. По услуге вопррос или ситуация ты выдаешь вывод и прогноз по ситуации, а также краткий пошаговый план действий."""

    def __init__(self, ai_provider: Optional[AIBaseProvider]):
        """Инициализация Use Case.

        Args:
            ai_provider: Экземпляр AI провайдера для генерации ответов
        """
        self.ai_provider = ai_provider
        self.logger = ServiceLogger(f"usecase.{self.service_key}")

    @abstractmethod
    def build_system_prompt(self, user_input: str = "") -> str:
        """
        Формирует system prompt для AI.
        Каждый наследник переопределяет этот метод для своей логики.

        Args:
            user_input: Опциональный ввод пользователя для контекстуализации

        Returns:
            System prompt для AI
        """
        pass

    @abstractmethod
    def build_user_message(self, user_input: str) -> str:
        """
        Формирует сообщение пользователя для AI.

        Args:
            user_input: Ввод пользователя

        Returns:
            Сообщение для AI
        """
        pass

    async def execute(self, user_input: str, **kwargs) -> UseCaseResult:
        """
        Выполняет Use Case.

        Args:
            user_input: Ввод пользователя
            **kwargs: Дополнительные параметры

        Returns:
            UseCaseResult с результатом выполнения
        """
        try:
            # Проверяем наличие AI провайдера
            if self.ai_provider is None:
                return UseCaseResult(
                    success=False,
                    error="AI сервис не настроен. Пожалуйста, проверьте конфигурацию и API ключ."
                )

            # Формируем промпты
            system_prompt = self.build_system_prompt(user_input)
            user_message = self.build_user_message(user_input)

            # Дополнительная валидация
            validation_error = self.validate_input(user_input)
            if validation_error:
                return UseCaseResult(
                    success=False,
                    error=validation_error
                )

            # Создаем запрос
            request = AIRequest(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=kwargs.get("temperature", 0.5),
                max_tokens=kwargs.get("max_tokens", 2000)
            )

            self.logger.info(
                f"Выполняю {self.service_name}: {user_input[:100]}...")

            # Отправляем запрос к AI (передаем kwargs для retry счетчика)
            response = await self.ai_provider.generate(request, **kwargs)

            # Пост-обработка ответа
            processed_content = self.post_process(response.content)

            self.logger.info(f"Успешно выполнено: {self.service_name}")

            return UseCaseResult(
                success=True,
                content=processed_content,
                model=response.model,
                usage=response.usage
            )

        except Exception as e:
            self.logger.exception(
                f"Ошибка выполнения {self.service_name}: {e}")
            return UseCaseResult(
                success=False,
                error=str(e)
            )

    def validate_input(self, user_input: str) -> Optional[str]:
        """
        Валидирует ввод пользователя.
        Переопределите в наследниках для добавления специфичной валидации.

        Args:
            user_input: Ввод пользователя

        Returns:
            Сообщение об ошибке или None, если валидация прошла
        """
        if not user_input or not user_input.strip():
            return "Пожалуйста, введите непустой текст."

        if len(user_input) > 10000:
            return "Слишком длинный текст. Пожалуйста, сократите до 10000 символов."

        return None

    def post_process(self, content: str, **kwargs) -> str:
        """
        Пост-обработка ответа от AI.
        Переопределите в наследниках для форматирования вывода.

        Args:
            content: Ответ от AI
            **kwargs: Дополнительные параметры для наследников

        Returns:
            Обработанный контент
        """
        content = content.strip()
        return content
