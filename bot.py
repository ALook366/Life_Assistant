"""
DeepBuddy - Telegram Bot
Основной файл запуска бота.

Автор: DeepBuddy Team
Версия: 1.0.0
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import get_config
from infrastructure import setup_logging
from core import get_orchestrator
from handlers import register_commands, register_messages
from keyboards.main_menu import get_main_keyboard


logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """
    Выполняется при запуске бота.
    """
    logger.info("=" * 50)
    logger.info("DeepBuddy starting...")
    logger.info("=" * 50)

    # Инициализируем Orchestrator
    orchestrator = get_orchestrator()
    logger.info(f"AI provider: {orchestrator.provider_type}")
    if orchestrator.ai_provider:
        logger.info(f"Model: {orchestrator.ai_provider.model}")
    else:
        logger.warning("AI provider not initialized!")
    logger.info(f"Services loaded: {len(orchestrator.get_all_services())}")

    # Отправляем тестовое сообщение себе (опционально)
    # await bot.send_message(chat_id=YOUR_ID, text="Bot started!")

    logger.info("Bot is ready!")


async def on_shutdown(bot: Bot):
    """
    Выполняется при остановке бота.
    """
    logger.info("DeepBuddy stopping...")
    logger.info("Goodbye!")


async def main():
    """
    Главная функция запуска бота.
    """
    # Загружаем конфигурацию
    try:
        config = get_config()
    except ValueError as e:
        print(f"\nERROR: {e}")
        print("\nPlease create .env file with your Telegram bot token!")
        print("Example: TELEGRAM_BOT_TOKEN=your_token_here")
        return
    except Exception as e:
        print(f"\nUnexpected error loading config: {e}")
        return

    # Настраиваем логирование
    setup_logging(
        log_level=config.log_level,
        debug=config.debug
    )

    logger.info("Запуск DeepBuddy Telegram Bot...")

    # Инициализация бота и диспетчера
    storage = MemoryStorage()
    try:
        bot = Bot(token=config.bot.token)
    except Exception as e:
        logger.error(f"Failed to create bot instance: {e}")
        print(f"\nERROR: Failed to create bot: {e}")
        print("Please check your TELEGRAM_BOT_TOKEN in .env file")
        return
    dp = Dispatcher(storage=storage)

    # Глобальный обработчик ошибок
    @dp.error()
    async def global_error_handler(update, exception):
        logger.exception(f"Unhandled exception: {exception}")
        if update.message:
            await update.message.answer(
                "❌ Произошла непредвиденная ошибка. Пожалуйста, попробуйте позже.",
                reply_markup=get_main_keyboard()
            )
        return True

    # Регистрация обработчиков
    register_commands(dp)
    register_messages(dp)

    # Запуск
    try:
        await on_startup(bot)
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Polling interrupted by user")
    except Exception as e:
        error_msg = str(e)
        if "invalid token" in error_msg.lower() or "token is invalid" in error_msg.lower():
            logger.error(
                "Telegram bot token is invalid! Please check your .env file.")
            print("\nERROR: Telegram token is invalid!")
            print("Please check your TELEGRAM_BOT_TOKEN in .env file")
        else:
            logger.exception(f"Critical error: {e}")
            print(f"\nERROR: {e}")
    finally:
        await on_shutdown(bot)
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"ERROR: {e}")
