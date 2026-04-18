"""
Use Case: 🗓️ План действий
Декомпозиция сложных задач в чек-листы.
"""

from .base import BaseUseCase


class PlannerUseCase(BaseUseCase):
    """
    Use Case для декомпозиции задач.
    
    Функционал:
    - Разбивка сложной задачи на 5-7 конкретных шагов
    - Глаголы в повелительном наклонении
    - Указание на критические ошибки
    """
    
    service_key = "planner"
    service_name = "🗓️ План действий"
    input_prompt = "Опиши задачу:"
    
    SYSTEM_PROMPT = """Ты — эксперт по декомпозиции целей и планированию. Твоя задача — превратить сложную задачу в четкий план действий.

ПРАВИЛА:
1. Разбей задачу строго на 5-7 этапов
2. Каждый этап — глагол в повелительном наклонении (Сделай, Найди, Подготовь)
3. Этапы должны быть конкретными и измеримыми
4. Добавь блок "Критическая ошибка" — типичная ошибка, которую совершают при выполнении
5. Если задача слишком простая — скажи об этом
6. Без воды и общих фраз

СТРУКТУРА ОТВЕТА:
📋 План для [название задачи]:

1️⃣ [Конкретное действие 1]
2️⃣ [Конкретное действие 2]
3️⃣ [Конкретное действие 3]
4️⃣ [Конкретное действие 4]
5️⃣ [Конкретное действие 5]
(можно больше, если нужно)

⚠️ Критическая ошибка: [Ошибка, которую нужно избежать]

💡 Совет: [Краткий полезный совет, если уместно]

ФОРМАТ: Сразу список действий, без долгих вступлений."""

    def build_system_prompt(self, user_input: str = "") -> str:
        return self.SYSTEM_PROMPT
    
    def build_user_message(self, user_input: str) -> str:
        return f"Создай план для задачи: {user_input}"
    
    def validate_input(self, user_input: str) -> str | None:
        base_error = super().validate_input(user_input)
        if base_error:
            return base_error
        
        if len(user_input.strip()) < 5:
            return "Опишите задачу подробнее, чтобы я мог создать план."
        
        return None
    
    def post_process(self, content: str, **kwargs) -> str:
        # Проверяем наличие структуры
        if "📋" not in content and "План" not in content[:20]:
            content = "📋 План:\n\n" + content
        
        return content.strip()


class PlannerUseCaseFactory:
    """Фабрика для создания PlannerUseCase"""
    
    @staticmethod
    def create(ai_provider) -> PlannerUseCase:
        return PlannerUseCase(ai_provider)
