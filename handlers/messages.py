"""
Обработчики сообщений Telegram бота DeepBuddy.
"""

import logging
import io
from typing import Optional
from aiogram import types, Router, F, Bot
from aiogram.fsm.context import FSMContext


from core import get_orchestrator
from handlers.commands import BotStates  # Используем общий BotStates
from keyboards import get_main_keyboard, get_service_keyboard

# Добавляем библиотеки для обработки файлов
import PyPDF2
from docx import Document


logger = logging.getLogger(__name__)

# Роутер для сообщений
router = Router()


async def extract_text_from_file(bot: Bot, file: types.Document) -> Optional[str]:
    """
    Извлекает текст из файла различных типов.

    Поддерживает: PDF, DOCX, TXT
    """
    try:
        # Скачиваем файл в память через bot (aiogram 3.x)
        file_obj = await bot.get_file(file.file_id)
        if file_obj.file_path is None:
            logger.error("File path is None")
            return None
            
        file_data = await bot.download_file(file_obj.file_path)

        # Читаем данные один раз
        file_bytes = file_data.read()

        # Определяем тип файла по расширению
        file_name = file.file_name.lower() if file.file_name else ""

        if file_name.endswith('.pdf'):
            # Обработка PDF
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()

        elif file_name.endswith('.docx'):
            # Обработка DOCX
            doc = Document(io.BytesIO(file_bytes))
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            return text.strip()

        elif file_name.endswith('.txt'):
            # Обработка TXT
            text = file_bytes.decode('utf-8')
            return text.strip()

        else:
            return None

    except Exception as e:
        logger.error(f"Error extracting text from file: {e}")
        return None


def split_long_message(text: str, max_length: int = 4000) -> list:
    """
    Разбивает длинное сообщение на части.
    Telegram имеет лимит 4096 символов на сообщение.
    """
    if len(text) <= max_length:
        return [text]

    parts = []
    current_part = []
    current_length = 0

    for line in text.split('\n'):
        line_length = len(line) + 1  # +1 для переноса строки

        if current_length + line_length > max_length:
            if current_part:
                parts.append('\n'.join(current_part))
                current_part = [line]
                current_length = line_length
            else:
                # Если одна строка слишком длинная, обрезаем её
                parts.append(line[:max_length])
                current_part = []
                current_length = 0
        else:
            current_part.append(line)
            current_length += line_length

    if current_part:
        parts.append('\n'.join(current_part))

    return parts


async def send_long_message(message: types.Message, text: str, reply_markup=None):
    """
    Отправляет длинное сообщение, разбивая его на части если нужно.
    """
    parts = split_long_message(text)

    for i, part in enumerate(parts):
        # Для последней части добавляем клавиатуру
        is_last = (i == len(parts) - 1)
        await message.answer(
            part,
            reply_markup=reply_markup if is_last else None
        )


@router.message()
async def handle_all_messages(message: types.Message, state: FSMContext):
    """
    Универсальный обработчик всех сообщений.
    """
    current_state = await state.get_state()
    orchestrator = get_orchestrator()

    # Если состояние не установлено - устанавливаем idle
    if current_state is None:
        await state.set_state(BotStates.idle)
        current_state = BotStates.idle.state

    # Проверяем команды отмены
    cancel_commands = ["📋 В меню", "[M] Menu", "❌ Отмена",
                       "[X] Cancel", "/cancel", "/menu", "/start"]
    if message.text and message.text in cancel_commands:
        if message.text == "/start":
            await state.clear()
            await state.set_state(BotStates.idle)
            provider_info = orchestrator.provider_type
            welcome = f"Hello! DeepBuddy with {provider_info}\nChoose a service:"
            await message.answer(welcome, reply_markup=get_main_keyboard())
            return
        await state.clear()
        await state.set_state(BotStates.idle)
        await message.answer("Choose service:", reply_markup=get_main_keyboard())
        return

    # Если в состоянии idle - проверяем выбор услуги
    if current_state == BotStates.idle.state:
        service_key = None
        if message.text:
            service_key = orchestrator.get_service_key_by_name(message.text)

            # Если точное совпадение не найдено - пробуем частичное (для надежности)
            if not service_key:
                # Проверяем, содержит ли текст номер услуги
                text_lower = message.text.lower().strip()
                for service in orchestrator.get_all_services().values():
                    if service.name.lower() in text_lower or text_lower.startswith(service.name.lower()[:3].lower()):
                        service_key = service.key
                        break

        if service_key:
            # Выбрана услуга
            service_info = orchestrator.get_service_info(service_key)
            if service_info:
                await state.update_data(current_service=service_key)
                await state.set_state(BotStates.waiting_for_input)
                await message.answer(
                    f"Selected: {service_info.name}\n\n{service_info.input_prompt}",
                    reply_markup=get_service_keyboard()
                )
                user_id = message.from_user.id if message.from_user else "unknown"
                logger.info(f"User {user_id} selected: {service_key}")
        else:
            # Неизвестная команда в idle
            await message.answer(
                "Please choose a service from the menu:",
                reply_markup=get_main_keyboard()
            )
        return

    # Если в состоянии waiting_for_input - обрабатываем запрос
    if current_state == BotStates.waiting_for_input.state:
        data = await state.get_data()
        service_key = data.get("current_service")

        if not service_key:
            await message.answer("Error: service not selected. Choose again:", reply_markup=get_main_keyboard())
            await state.set_state(BotStates.idle)
            return

        # Проверяем, что пользователь отправил текст или файл
        input_text = None
        if message.text:
            # Обработка текстового сообщения
            input_text = message.text
        elif message.document:
            # Обработка файла
            if message.bot:
                input_text = await extract_text_from_file(message.bot, message.document)
            if input_text is None:
                await message.answer(
                    "Unsupported file format. Please send text or PDF/DOCX/TXT file.",
                    reply_markup=get_service_keyboard()
                )
                return
        else:
            await message.answer(
                "Please send text or document for analysis.",
                reply_markup=get_service_keyboard()
            )
            return

        # Показываем индикатор печати
        if message.bot:
            await message.bot.send_chat_action(message.chat.id, "typing")

        try:
            processing = await message.answer("Processing...")
        except Exception:
            processing = None

        try:
            result = await orchestrator.process_request(service_key, input_text)

            if processing:
                await processing.delete()

            if result.success:
                # Используем новую функцию для отправки длинных сообщений
                content = result.content if result.content else "No response content"
                await send_long_message(
                    message,
                    content,
                    reply_markup=get_main_keyboard()
                )
                user_id = message.from_user.id if message.from_user else "unknown"
                logger.info(f"User {user_id}: {service_key} - OK")
                # Возвращаем в idle после успешного выполнения
                await state.set_state(BotStates.idle)
                return
            else:
                user_id = message.from_user.id if message.from_user else "unknown"
                await message.answer(
                    f"Error: {result.error}\nTry again.",
                    reply_markup=get_main_keyboard()
                )
                logger.error(f"User {user_id}: {service_key} - ERROR")
                # Возвращаем в idle после ошибки
                await state.set_state(BotStates.idle)
                return
        except Exception as e:
            logger.exception(f"Exception in process_request: {e}")
            if processing:
                try:
                    await processing.delete()
                except Exception:
                    pass
            await message.answer(
                f"Error: {str(e)[:200]}\nTry again.",
                reply_markup=get_main_keyboard()
            )
            # Возвращаем в idle после ошибки
            await state.set_state(BotStates.idle)
            return

    # По умолчанию - показываем меню
    await message.answer(
        "Please choose a service:",
        reply_markup=get_main_keyboard()
    )


def register_messages(dp):
    """Регистрирует роутер в диспетчере"""
    dp.include_router(router)
