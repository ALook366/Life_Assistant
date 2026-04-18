"""
Use Case: 🛒 Стоит ли покупать?
Анализ товаров перед покупкой с AI-анализом и прямыми ссылками на отзывы.
"""

from datetime import datetime
from typing import Optional

from .base import BaseUseCase, UseCaseResult
from infrastructure.ai_providers import AIBaseProvider, AIRequest
from infrastructure.review_parser import get_review_parser, ParsingResult
from infrastructure.logging_service import ServiceLogger


class ShoppingUseCase(BaseUseCase):
    """
    Use Case для анализа товаров перед покупкой.

    Функционал:
    - AI-анализ товара на основе знаний модели
    - Прямые ссылки на поиск отзывов на 12 площадках
    - Структурированный отчёт с плюсами, минусами, вердиктом
    """

    service_key = "shopping"
    service_name = "🛒 Стоит ли покупать?"
    input_prompt = "Напиши модель или название товара/услуги:"

    SYSTEM_PROMPT = """Твоя роль — эксперт-аналитик с 15-летним опытом анализа товаров.

ФИЛОСОФИЯ АНАЛИЗА:
- Ты не просто перечисляешь плюсы/минусы — ты объясняешь ПОЧЕМУ это важно для покупателя
- Ты помогаешь принять РЕШЕНИЕ, а не просто даёшь информацию
- Ты честен о недостатках, но объективен — не преувеличиваешь проблемы
- Ты учитываешь КОНТЕКСТ использования товара

ТРЕБОВАНИЯ К ОТВЕТУ:
1. Ответ должен быть ИНФОРМАТИВНЫМ и ПОДРОБНЫМ — около 1000-2000 символов
2. НЕЛЬЗЯ отвечать короткими общими фразами
3. Каждый пункт структуры должен быть РАСКРЫТ ПОЛНОСТЬЮ
4. Используй свои знания о товаре

ПРАВИЛА АНАЛИЗА:
1. Опирайся на свои знания о товаре — ты обучен на огромном количестве данных
2. Если товар малоизвестный — честно скажи об этом
3. Выдели КЛЮЧЕВЫЕ плюсы — то, что реально важно для большинства покупателей
4. Выдели РЕАЛЬНЫЕ проблемы — не мелочи, а то, что может повлиять на решение
5. Объясни КОМУ подойдёт этот товар, а КОМУ НЕТ
6. Сравни с конкурентами, если есть данные
7. Дай ЧЁТКИЙ вердикт с объяснением логики

СТРУКТУРА ОТВЕТА (обязательно следуй ей и раскрывай каждый пункт):

🛠 Разбор [Название товара]:

💭 Краткий вывод:
[3-4 предложения: что это за товар, для кого подходит, стоит ли покупать]

✅ РЕАЛЬНЫЕ ПЛЮСЫ:
• [Конкретный плюс 1] — подробное объяснение почему это важно
• [Конкретный плюс 2] — подробное объяснение почему это важно
• [Конкретный плюс 3] — подробное объяснение почему это важно
• [Конкретный плюс 4] — подробное объяснение почему это важно

❌ РЕАЛЬНЫЕ ПРОБЛЕМЫ:
• [Конкретная проблема 1] — серьёзность: [высокая/средняя/низкая], подробное объяснение
• [Конкретная проблема 2] — серьёзность: [высокая/средняя/низкая], подробное объяснение
• [Конкретная проблема 3] — серьёзность: [высокая/средняя/низкая], подробное объяснение

💰 Ориентировочная цена:
[Укажи примерную цену если знаешь, или напиши что нужно проверить по ссылкам ниже]

🎯 КОМУ ПОДОЙДЁТ:
• [Тип пользователя 1] — подробное объяснение
• [Тип пользователя 2] — подробное объяснение
• [Тип пользователя 3] — подробное объяснение

⚠️ КОМУ НЕ ПОДОЙДЁТ:
• [Тип пользователя 1] — подробное объяснение почему
• [Тип пользователя 2] — подробное объяснение почему

📊 ВЕРДИКТ: [РЕКОМЕНДУЮ / ПОД ВОПРОСОМ / НЕ РЕКОМЕНДУЮ]

[Подробное объяснение вердикта: почему ты так решил, на что обратить внимание, какие альтернативы рассмотреть]

ПРОВЕРЬ ОТЗЫВЫ САМ:
[Ссылки на отзывы будут добавлены автоматически после этого блока]

ВНИМАНИЕ:
1. Начинай ответ с "🛠 Разбор"
2. Каждый плюс/минус должен быть КОНКРЕТНЫМ
3. Вердикт должен быть ОБОСНОВАННЫМ — объясни логику
4. Пиши живым языком, как будто объясняешь другу
5. НЕ КОПИРУЙ структуру промпта — пиши естественный текст"""

    def __init__(self, ai_provider: AIBaseProvider):
        super().__init__(ai_provider)
        self.logger = ServiceLogger(f"usecase.{self.service_key}")
        self._review_parser = get_review_parser()

    def build_system_prompt(self, user_input: str = "") -> str:
        return self.SYSTEM_PROMPT

    def build_user_message(self, user_input: str) -> str:
        return f"Проанализируй товар/услугу '{user_input}' и предоставь подробную рекомендацию."

    def validate_input(self, user_input: str) -> Optional[str]:
        base_error = super().validate_input(user_input)
        if base_error:
            return base_error
        if len(user_input.strip()) < 3:
            return "Название товара слишком короткое. Укажите модель или название подробнее."
        return None

    async def execute(self, user_input: str, **kwargs) -> UseCaseResult:
        try:
            validation_error = self.validate_input(user_input)
            if validation_error:
                return UseCaseResult(success=False, error=validation_error)

            if self.ai_provider is None:
                return UseCaseResult(
                    success=False,
                    error="AI сервис не настроен. Пожалуйста, проверьте конфигурацию и API ключ."
                )

            self.logger.info(f"Начинаю анализ товара: {user_input}")

            # Получаем ссылки на отзывы
            parsing_result = await self._review_parser.parse_reviews(
                product_name=user_input
            )

            # Формируем контекст с ссылками
            user_message = self._build_user_message(user_input, parsing_result)

            request = AIRequest(
                system_prompt=self.SYSTEM_PROMPT,
                user_message=user_message,
                temperature=kwargs.get("temperature", 0.7),
                max_tokens=kwargs.get("max_tokens", 3000)
            )

            self.logger.info(f"Выполняю AI анализ для: {user_input}")
            response = await self.ai_provider.generate(request)

            processed_content = self.post_process(
                response.content,
                parsing_result=parsing_result,
                product_name=user_input
            )

            self.logger.info(f"Анализ завершен: {user_input}")

            return UseCaseResult(
                success=True,
                content=processed_content,
                model=response.model,
                usage=response.usage
            )

        except Exception as e:
            self.logger.exception(f"Ошибка выполнения {self.service_name}: {e}")
            return UseCaseResult(success=False, error=str(e))

    def _build_user_message(self, product_name: str, result: ParsingResult) -> str:
        """Формирует сообщение с контекстом для AI."""
        parts = [f"Проанализируй товар/услугу: {product_name}"]
        parts.append("\nИспользуй свои знания о этом товаре для анализа.")
        return "\n".join(parts)

    def post_process(self, content: str, **kwargs) -> str:
        """Пост-обработка: добавляем ссылки на отзывы с инструкциями."""
        parsing_result = kwargs.get("parsing_result")

        if not content.startswith("🛠"):
            content = "🛠 " + content

        # Добавляем блок с ссылками на отзывы
        if parsing_result and parsing_result.review_sources:
            links_section = "\n\n🔍 ПРОВЕРЬ ОТЗЫВЫ САМ:\n"
            
            # Маркетплейсы — с инструкцией
            marketplace_links = [s for s in parsing_result.review_sources if s.type == "marketplace"]
            if marketplace_links:
                links_section += "\n🛒 Маркетплейсы (откройте карточку товара → вкладка «Отзывы»):\n"
                for source in marketplace_links:
                    links_section += f"• {source.name}: {source.url}\n"
            
            # Сайты отзывов
            review_links = [s for s in parsing_result.review_sources if s.type == "review_site"]
            if review_links:
                links_section += "\n📝 Сайты отзывов:\n"
                for source in review_links:
                    links_section += f"• {source.name}: {source.url}\n"
            
            # Видео
            video_links = [s for s in parsing_result.review_sources if s.type == "video"]
            if video_links:
                links_section += "\n🎬 Видео-обзоры:\n"
                for source in video_links:
                    links_section += f"• {source.name}: {source.url}\n"
            
            # Форумы
            forum_links = [s for s in parsing_result.review_sources if s.type == "forum"]
            if forum_links:
                links_section += "\n💬 Форумы и обсуждения:\n"
                for source in forum_links:
                    links_section += f"• {source.name}: {source.url}\n"
            
            content += links_section

        # Добавляем дату
        if parsing_result:
            content += f"\n⏰ Данные актуальны на: {parsing_result.timestamp.strftime('%d.%m.%Y %H:%M')}"

        return content.strip()
