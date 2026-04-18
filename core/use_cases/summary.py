"""
Use Case: 💡 Суть текста (Саммари)
Быстрое сжатие длинных текстов до ключевых фактов.
"""

from .base import BaseUseCase, UseCaseResult


class SummaryUseCase(BaseUseCase):
    """
    Use Case для создания саммари текста.
    
    Функционал:
    - Сжатие текста до 3-5 ключевых фактов
    - Выделение итога
    - Игнорирование воды и воды
    """
    
    service_key = "summary"
    service_name = "💡 Суть текста"
    input_prompt = "Пришли текст для анализа:"
    
    SYSTEM_PROMPT = """Ты — аналитический модуль для быстрого извлечения смысла из текста.
Твоя единственная задача: сжать информацию до критических важных фактов.

ПРАВИЛА:
1. Выдели 3-5 ключевых тезиса из текста
2. Сделай итоговый вывод (1-2 предложения)
3. Игнорируй вежливости, воду, повторы
4. Если прислан URL, но нет текста — напиши "Пришли текст, по ссылке я пройти не могу"
5. Максимальный ответ — 500 символов

ФОРМАТ ОТВЕТА:
Сначала тезисы (каждый с маркером • или ⭐), затем итог.
Начни ответ с "📌 Суть в 3 фактах:" или "📌 Суть в X фактах:"."""

    def build_system_prompt(self, user_input: str = "") -> str:
        return self.SYSTEM_PROMPT
    
    def build_user_message(self, user_input: str) -> str:
        # Если пользователь прислал ссылку, добавляем контекст
        if user_input.startswith(("http://", "https://")):
            return f"Проанализируй содержание по этой ссылке: {user_input}"
        return user_input
    
    def validate_input(self, user_input: str) -> str | None:
        # Базовая валидация
        base_error = super().validate_input(user_input)
        if base_error:
            return base_error
        
        # Проверка что это не слишком короткий бессмысленный текст
        if len(user_input.strip()) < 10:
            return "Текст слишком короткий для анализа. Пришлите текст подлиннее."
        
        return None
    
    def post_process(self, content: str, **kwargs) -> str:
        # Гарантируем формат начала ответа
        if not content.startswith("📌"):
            content = "📌 " + content
        
        # Добавляем лимит по длине
        lines = content.split("\n")
        if len(lines) > 10:
            content = "\n".join(lines[:10])
        
        return content.strip()


class SummaryUseCaseFactory:
    """Фабрика для создания SummaryUseCase"""
    
    @staticmethod
    def create(ai_provider) -> SummaryUseCase:
        return SummaryUseCase(ai_provider)
