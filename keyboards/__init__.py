"""
Клавиатуры для Telegram бота DeepBuddy.
"""

from .main_menu import (
    get_main_keyboard,
    get_service_keyboard,
    is_service_key
)

__all__ = [
    "get_main_keyboard",
    "get_service_keyboard",
    "is_service_key"
]
