"""
Сервис для анализа отзывов о товарах и услугах.
Генерирует читаемые ссылки на поиск отзывов и использует AI для анализа.
"""

import asyncio
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

from infrastructure.logging_service import ServiceLogger


logger = ServiceLogger("review_parser")


@dataclass
class PriceInfo:
    """Информация о цене с маркетплейса"""
    source: str
    url: str
    price: float = 0
    original_price: float = 0
    discount_percent: int = 0
    is_promotion: bool = False
    promotion_ends: str = ""
    currency: str = "₽"


@dataclass
class ReviewSource:
    """Источник отзывов — ссылка на поиск отзывов по товару"""
    name: str
    url: str
    type: str  # "marketplace", "review_site", "video", "forum"


@dataclass
class Review:
    """Отзыв с площадки"""
    source: str
    url: str
    author: str
    date: str
    rating: int
    title: str
    content: str
    is_positive: bool
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)


@dataclass
class ParsingResult:
    """Результат анализа отзывов"""
    product_name: str
    reviews: List[Review]
    sources_used: List[str]
    review_sources: List[ReviewSource]
    positive_count: int
    negative_count: int
    neutral_count: int
    overall_positive_pct: float
    overall_negative_pct: float
    avg_rating: float
    prices: List[PriceInfo] = field(default_factory=list)
    min_price: float = 0
    min_price_source: str = ""
    min_price_url: str = ""
    min_price_promotion: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    product_info: List = field(default_factory=list)


class ReviewParser:
    """
    Генератор ссылок на отзывы.
    Создаёт читаемые ссылки на поиск отзывов на различных площадках.
    """

    # Площадки с шаблонами URL. Используем кириллицу напрямую - браузеры корректно обрабатывают.
    REVIEW_SOURCES = [
        {
            "key": "wildberries",
            "name": "Wildberries",
            "type": "marketplace",
            "url_template": "https://www.wildberries.ru/catalog/0/search.aspx?search={query}",
            "review_note": "Откройте карточку товара → вкладка «Отзывы»"
        },
        {
            "key": "ozon",
            "name": "Ozon",
            "type": "marketplace",
            "url_template": "https://www.ozon.ru/search/?text={query}&from_global=true",
            "review_note": "Откройте карточку товара → раздел «Отзывы»"
        },
        {
            "key": "yandex_market",
            "name": "Яндекс Маркет",
            "type": "marketplace",
            "url_template": "https://market.yandex.ru/search?text={query}",
            "review_note": "Откройте карточку товара → вкладка «Отзывы»"
        },
        {
            "key": "dns",
            "name": "DNS Shop",
            "type": "marketplace",
            "url_template": "https://www.dns-shop.ru/search/?q={query}",
            "review_note": "Откройте карточку товара → блок «Отзывы»"
        },
        {
            "key": "citilink",
            "name": "Ситилинк",
            "type": "marketplace",
            "url_template": "https://www.citilink.ru/search/?text={query}",
            "review_note": "Откройте карточку товара → раздел «Отзывы»"
        },
        {
            "key": "mvideo",
            "name": "М.Видео",
            "type": "marketplace",
            "url_template": "https://www.mvideo.ru/search?text={query}",
            "review_note": "Откройте карточку товара → вкладка «Отзывы»"
        },
        {
            "key": "otzovik",
            "name": "Отзовик",
            "type": "review_site",
            "url_template": "https://otzovik.com/search/?query={query}",
            "review_note": "Страницы с отзывами пользователей"
        },
        {
            "key": "irecommend",
            "name": "IRecommend",
            "type": "review_site",
            "url_template": "https://irecommend.ru/search?query={query}",
            "review_note": "Отзывы и обзоры от пользователей"
        },
        {
            "key": "youtube",
            "name": "YouTube обзоры",
            "type": "video",
            "url_template": "https://www.youtube.com/results?search_query={query}+обзор+отзыв",
            "review_note": "Видео-обзоры и отзывы"
        },
        {
            "key": "4pda",
            "name": "4pda форум",
            "type": "forum",
            "url_template": "https://4pda.to/forum/index.php?act=search&source=all&query={query}",
            "review_note": "Обсуждения на форуме"
        },
        {
            "key": "habr",
            "name": "Habr",
            "type": "forum",
            "url_template": "https://habr.com/ru/search/?q={query}&target_type=posts",
            "review_note": "Статьи и обсуждения"
        },
        {
            "key": "google",
            "name": "Google отзывы",
            "type": "review_site",
            "url_template": "https://www.google.com/search?q={query}+отзывы+обзор",
            "review_note": "Результаты поиска Google"
        }
    ]

    async def parse_reviews(
        self,
        product_name: str,
        sources: Optional[List[str]] = None,
        max_reviews_per_source: int = 50
    ) -> ParsingResult:
        """
        Генерирует ссылки на поиск отзывов для указанного товара.
        """
        if sources is None:
            sources = [s["key"] for s in self.REVIEW_SOURCES]

        logger.info(f"Генерация ссылок для: {product_name}")

        review_sources = []
        sources_used = []

        for source_cfg in self.REVIEW_SOURCES:
            if source_cfg["key"] not in sources:
                continue

            # Формируем URL с кириллицей напрямую (браузеры корректно обрабатывают)
            url = source_cfg["url_template"].format(query=product_name)

            review_sources.append(ReviewSource(
                name=source_cfg["name"],
                url=url,
                type=source_cfg["type"]
            ))
            sources_used.append(source_cfg["key"])

        return ParsingResult(
            product_name=product_name,
            reviews=[],
            sources_used=sources_used,
            review_sources=review_sources,
            positive_count=0,
            negative_count=0,
            neutral_count=0,
            overall_positive_pct=0,
            overall_negative_pct=0,
            avg_rating=0,
            prices=[],
            product_info=[]
        )

    async def close(self):
        pass


# Глобальный экземпляр
_review_parser: Optional[ReviewParser] = None


def get_review_parser() -> ReviewParser:
    global _review_parser
    if _review_parser is None:
        _review_parser = ReviewParser()
    return _review_parser
