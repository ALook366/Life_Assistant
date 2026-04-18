"""
Клавиатуры для Telegram бота DeepBuddy.
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from core.orchestrator import get_orchestrator


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """
    Возвращает главное меню бота, генерируется динамически из зарегистрированных сервисов.
    """
    builder = ReplyKeyboardBuilder()
    orchestrator = get_orchestrator()
    
    for service_name in orchestrator.get_menu_items():
        builder.button(text=service_name)

    builder.adjust(2)

    return builder.as_markup(resize_keyboard=True, one_time_keyboard=False)


def get_service_keyboard() -> ReplyKeyboardMarkup:
    """
    Возвращает клавиатуру для возврата в меню.
    """
    builder = ReplyKeyboardBuilder()
    builder.button(text="[M] Menu")
    return builder.as_markup(resize_keyboard=True)


def get_settings_keyboard() -> InlineKeyboardMarkup:
    """
    Возвращает inline клавиатуру настроек.
    """
    builder = InlineKeyboardBuilder()

    builder.button(text="Change Provider", callback_data="settings_provider")
    builder.button(text="Info", callback_data="settings_info")
    builder.button(text="Back", callback_data="settings_back")

    builder.adjust(2)

    return builder.as_markup()


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """
    Возвращает клавиатуру с кнопкой отмены.
    """
    builder = ReplyKeyboardBuilder()
    builder.button(text="[X] Cancel")
    return builder.as_markup(resize_keyboard=True)


def get_confirm_keyboard() -> ReplyKeyboardMarkup:
    """
    Возвращает клавиатуру подтверждения.
    """
    builder = ReplyKeyboardBuilder()
    builder.button(text="[Y] Yes")
    builder.button(text="[N] No")
    return builder.as_markup(resize_keyboard=True)


def is_service_key(text: str) -> bool:
    """Проверяет, является ли текст ключом услуги"""
    orchestrator = get_orchestrator()
    return text in orchestrator.get_menu_items()
