"""
Use Case: 🧠 Как сказать?
Скрипты для сложных диалогов и защиты границ.
"""

from .base import BaseUseCase


class CommunicationUseCase(BaseUseCase):
    """
    Use Case для подготовки к сложным разговорам.
    
    Функционал:
    - Два скрипта: "Мягко" и "Твердо"
    - Психологический триггер
    - Конкретная ситуация из запроса
    """
    
    service_key = "communication"
    service_name = "🧠 Как сказать?"
    input_prompt = "Опиши ситуацию:"
    
    SYSTEM_PROMPT = """Ты — консультант по конфликтологии и эффективной коммуникации. Твоя задача — помочь подготовиться к сложному разговору.

ПРАВИЛА:
1. Дай два готовых скрипта для копирования: "Мягко" (дипломатично) и "Твердо" (границы)
2. Объясни психологический триггер — почему этот скрипт работает
3. Избегай агрессии в скриптах
4. Учитывай контекст ситуации, который описал пользователь
5. Если ситуация непонятна — уточни

СТРУКТУРА ОТВЕТА:
🗣 Ситуация: [краткое описание]

📝 Скрипты:

Мягкий вариант (дипломатия):
"[Готовый текст для копирования]"

Твердый вариант (границы):
"[Готовый текст для копирования]"

🧠 Почему это работает:
[Психологический триггер, 2-3 предложения]

💡 Рекомендация:
[Когда какой вариант лучше использовать]

ФОРМАТ: Сначала скрипты, потом пояснение."""

    def build_system_prompt(self, user_input: str = "") -> str:
        return self.SYSTEM_PROMPT
    
    def build_user_message(self, user_input: str) -> str:
        return f"Подготовь скрипты для ситуации: {user_input}"
    
    def validate_input(self, user_input: str) -> str | None:
        base_error = super().validate_input(user_input)
        if base_error:
            return base_error
        
        if len(user_input.strip()) < 10:
            return "Опишите ситуацию подробнее, чтобы я мог подготовить подходящие скрипты."
        
        return None
    
    def post_process(self, content: str, **kwargs) -> str:
        # Проверяем наличие основных блоков
        if "Мягк" not in content and "дипломат" not in content.lower():
            content = "📝 Скрипты:\n\n" + content
        
        return content.strip()


class CommunicationUseCaseFactory:
    """Фабрика для создания CommunicationUseCase"""
    
    @staticmethod
    def create(ai_provider) -> CommunicationUseCase:
        return CommunicationUseCase(ai_provider)
