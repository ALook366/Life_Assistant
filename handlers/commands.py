"""
Обработчики команд Telegram бота DeepBuddy.
"""

import logging
from aiogram import types, Dispatcher, Router
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from core import get_orchestrator
from keyboards import get_main_keyboard, get_service_keyboard, is_service_key


logger = logging.getLogger(__name__)

# Роутер для команд
router = Router()


# Состояния FSM
class BotStates(StatesGroup):
    """Состояния бота для FSM"""
    idle = State()           # Ожидание выбора услуги
    waiting_for_input = State()  # Ожидание ввода данных от пользователя


# Хендлеры команд
@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    """
    Обработчик команды /start.
    Показывает приветствие и главное меню.
    """
    # Очищаем состояние
    await state.clear()
    await state.set_state(BotStates.idle)

    orchestrator = get_orchestrator()
    provider_info = orchestrator.provider_type

    welcome_text = (
        f"Hello! DeepBuddy AI assistant.\n\n"
        f"I can help you:\n"
        f"- [1] Summarize Text\n"
        f"- [2] Should I Buy?\n"
        f"- [3] Action Plan\n"
        f"- [4] How to Say?\n\n"
        f"AI Provider: {provider_info}\n\n"
        f"Choose a service:"
    )

    await message.answer(welcome_text, reply_markup=get_main_keyboard())
    user_id = message.from_user.id if message.from_user else "unknown"
    logger.info(f"User {user_id} started the bot")


@router.message(Command("menu"))
async def cmd_menu(message: types.Message, state: FSMContext):
    """Показывает главное меню"""
    await state.clear()
    await state.set_state(BotStates.idle)
    await message.answer("Choose service:", reply_markup=get_main_keyboard())


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Показывает справку"""
    help_text = (
        "Help for DeepBuddy\n\n"
        "/start - Restart bot\n"
        "/menu - Show menu\n"
        "/help - Show this help\n\n"
        "Choose a service and send me data to analyze."
    )

    await message.answer(help_text, reply_markup=get_main_keyboard())


@router.message(Command("status"))
async def cmd_status(message: types.Message):
    """Показывает статус бота"""
    orchestrator = get_orchestrator()
    
    model_info = "Not configured"
    if orchestrator.ai_provider:
        model_info = orchestrator.ai_provider.model

    status_text = (
        f"DeepBuddy Status\n\n"
        f"AI Provider: {orchestrator.provider_type}\n"
        f"Model: {model_info}\n"
        f"Services: {len(orchestrator.get_all_services())}\n\n"
        "All systems operational!"
    )

    await message.answer(status_text, reply_markup=get_main_keyboard())


@router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    """Отменяет текущее действие"""
    await state.clear()
    await state.set_state(BotStates.idle)
    await message.answer("Cancelled. Choose service:", reply_markup=get_main_keyboard())


def register_commands(dp: Dispatcher):
    """Регистрирует роутер в диспетчере"""
    dp.include_router(router)


# Экспортируем router и BotStates для использования в messages
__all__ = ['router', 'BotStates']
