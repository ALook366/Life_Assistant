"""
Модуль конфигурации приложения DeepBuddy.
Управляет настройками из переменных окружения.
"""

from dataclasses import dataclass
from typing import Optional
import os
from pathlib import Path


@dataclass
class BotConfig:
    """Конфигурация Telegram бота"""
    token: str

    def __post_init__(self):
        if not self.token or self.token == "ВАШ_ТЕЛЕГРАМ_ТОКЕН":
            raise ValueError(
                "Telegram token is not configured. Create .env file")


@dataclass
class AIProviderConfig:
    """Конфигурация AI провайдера"""
    provider_type: str  # deepseek, openai, anthropic, ollama, free, openrouter
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: str = "auto"
    temperature: float = 0.5
    max_tokens: int = 2000
    auto_select: bool = True  # Автовыбор модели для openrouter

    def __post_init__(self):
        # Валидация для платных провайдеров
        paid_providers = ["deepseek", "openai", "anthropic", "openrouter"]
        if self.provider_type in paid_providers and not self.api_key:
            raise ValueError(
                f"❌ API ключ не настроен для провайдера {self.provider_type}")


@dataclass
class AppConfig:
    """Основная конфигурация приложения"""
    bot: BotConfig
    ai_provider: AIProviderConfig
    debug: bool = False
    log_level: str = "INFO"


def load_config() -> AppConfig:
    """
    Загружает конфигурацию из переменных окружения.
    Создает файл .env.example если его нет.
    """
    # Загрузка переменных окружения из .env файла
    from dotenv import load_dotenv

    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    elif not Path(".env").exists():
        # Создаем пример .env файла
        create_env_example()

    # Конфигурация бота
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "ВАШ_ТЕЛЕГРАМ_ТОКЕН")

    # Конфигурация AI провайдера
    provider_type = os.getenv("AI_PROVIDER", "openrouter").lower()

    # Принудительно используем openrouter для автовыбора модели
    if provider_type not in ["openrouter", "free", "mock"]:
        provider_type = "openrouter"
    api_key = os.getenv("AI_API_KEY", "")
    base_url = os.getenv("AI_BASE_URL", "").strip() or None
    model = os.getenv("AI_MODEL", get_default_model(provider_type))
    temperature = float(os.getenv("AI_TEMPERATURE", "0.5"))
    max_tokens = int(os.getenv("AI_MAX_TOKENS", "2000"))
    auto_select = os.getenv("AI_AUTO_SELECT", "true").lower() == "true"

    # Уровень логирования
    debug = os.getenv("DEBUG", "false").lower() == "true"
    log_level = os.getenv("LOG_LEVEL", "INFO")

    return AppConfig(
        bot=BotConfig(token=bot_token),
        ai_provider=AIProviderConfig(
            provider_type=provider_type,
            api_key=api_key or None,
            base_url=base_url or None,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            auto_select=auto_select
        ),
        debug=debug,
        log_level=log_level
    )


def get_default_model(provider: str) -> str:
    """Возвращает модель по умолчанию для провайдера"""
    defaults = {
        "deepseek": "auto",
        "openai": "auto",
        "anthropic": "auto",
        "ollama": "auto",
        "openrouter": "auto",  # Автовыбор
        "free": "auto"
    }
    return defaults.get(provider, "auto")


def create_env_example():
    """Создает файл .env.example с настройками"""
    env_content = """# ============================================
# DeepBuddy - Конфигурация
# ============================================

# --- Telegram Bot ---
TELEGRAM_BOT_TOKEN=ВАШ_ТЕЛЕГРАМ_ТОКЕН

# --- AI Провайдер ---
# Доступные варианты: deepseek, openai, anthropic, ollama, free
AI_PROVIDER=deepseek

# API ключ (не требуется для free/ollama локальных)
AI_API_KEY=ВАШ_API_КЛЮЧ

# Базовый URL (опционально, для прокси/локальных моделей)
AI_BASE_URL=

# Модель (по умолчанию: deepseek-chat)
AI_MODEL=deepseek-chat

# Параметры генерации
AI_TEMPERATURE=0.5
AI_MAX_TOKENS=2000

# --- Настройки приложения ---
DEBUG=false
LOG_LEVEL=INFO
"""
    Path(".env.example").write_text(env_content, encoding="utf-8")


# Глобальный экземпляр конфигурации
_config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Возвращает глобальный экземпляр конфигурации (singleton)"""
    global _config
    if _config is None:
        _config = load_config()
    return _config
