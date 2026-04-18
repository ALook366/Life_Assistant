"""
Обработчики Telegram бота DeepBuddy.
Содержит все обработчики сообщений и команд.
"""

from .commands import router as commands_router, register_commands
from .messages import router as messages_router, register_messages

__all__ = [
    "commands_router",
    "messages_router",
    "register_commands",
    "register_messages"
]
