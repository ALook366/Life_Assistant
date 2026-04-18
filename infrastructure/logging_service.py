"""
Сервис логирования для приложения DeepBuddy.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    debug: bool = False
) -> logging.Logger:
    """
    Настраивает систему логирования для приложения.
    
    Args:
        log_level: Уровень логирования (DEBUG, INFO, WARNING, ERROR)
        log_file: Путь к файлу логов (опционально)
        debug: Включить режим отладки
        
    Returns:
        Настроенный корневой логгер
    """
    level = getattr(logging, log_level.upper(), logging.INFO)
    if debug:
        level = logging.DEBUG
    
    # Формат логов
    detailed_format = "%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s"
    simple_format = "%(asctime)s | %(levelname)-8s | %(message)s"
    
    formatter_detailed = logging.Formatter(detailed_format, datefmt="%Y-%m-%d %H:%M:%S")
    formatter_simple = logging.Formatter(simple_format, datefmt="%H:%M:%S")
    
    # Корневой логгер
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Очищаем существующие обработчики
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Консольный обработчик с UTF-8 кодировкой для Windows
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter_simple)
    # Используем UTF-8 для корректного отображения символов
    try:
        console_handler.stream.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass  # Если не удалось изменить кодировку, продолжаем как есть
    root_logger.addHandler(console_handler)
    
    # Файловый обработчик (если указан)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter_detailed)
        root_logger.addHandler(file_handler)
    
    # Настройка для сторонних библиотек
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Логирование настроено: level={log_level}, debug={debug}")
    
    return root_logger


class RequestLogger:
    """
    Класс для логирования запросов к AI.
    """
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
    
    def log_request(
        self, 
        user_id: int, 
        service: str, 
        message: str, 
        preview: bool = True
    ):
        """Логирует запрос пользователя"""
        msg_preview = message[:200] + "..." if len(message) > 200 else message
        self.logger.info(f"[User {user_id}] {service}: {msg_preview}")
    
    def log_response(
        self, 
        user_id: int, 
        service: str, 
        response: str, 
        model: str,
        success: bool,
        error: Optional[str] = None
    ):
        """Логирует ответ от AI"""
        if success:
            preview = response[:200] + "..." if len(response) > 200 else response
            self.logger.info(f"[User {user_id}] {service} -> {model}: {preview}")
        else:
            self.logger.error(f"[User {user_id}] {service} ERROR: {error}")
    
    def log_usage(
        self,
        user_id: int,
        service: str,
        prompt_tokens: int,
        completion_tokens: int,
        model: str
    ):
        """Логирует использование токенов"""
        total = prompt_tokens + completion_tokens
        self.logger.info(
            f"[User {user_id}] {service} usage: {prompt_tokens}+{completion_tokens}={total} tokens ({model})"
        )


class ServiceLogger:
    """
    Логгер для сервисов приложения.
    """
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def debug(self, msg: str, *args, **kwargs):
        self.logger.debug(msg, *args, **kwargs)
    
    def info(self, msg: str, *args, **kwargs):
        self.logger.info(msg, *args, **kwargs)
    
    def warning(self, msg: str, *args, **kwargs):
        self.logger.warning(msg, *args, **kwargs)
    
    def error(self, msg: str, *args, **kwargs):
        self.logger.error(msg, *args, **kwargs)
    
    def exception(self, msg: str, *args, **kwargs):
        self.logger.exception(msg, *args, **kwargs)
