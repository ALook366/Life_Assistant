# DeepBuddy 🤖

**Telegram Bot с AI-ассистентом для повседневных задач**

DeepBuddy — это интеллектуальный Telegram-бот, который помогает пользователям экономить время и ментальную энергию. Бот предоставляет 4 основные функции: саммари текста, анализ товаров с отзывами, планирование задач и подготовку к сложным разговорам.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Возможности

| Функция | Описание |
|---------|----------|
| 💡 **Summarize Text** | Быстрое саммари текстов, статей и файлов (PDF, DOCX, TXT) |
| 🛒 **Should I Buy?** | Анализ товаров и услуг: поиск отзывов, плюсы/минусы, рекомендации, сравнение цен |
| 🗓️ **Action Plan** | Пошаговый план действий для любой задачи или цели |
| 🧠 **How to Say?** | Готовые скрипты для сложных диалогов и критических ситуаций |

## 🏗 Архитектура

Проект построен по принципам **Clean Architecture** с четким разделением слоёв:

```
DeepBuddy/
├── config/              # Конфигурация из переменных окружения
├── core/                # Бизнес-логика
│   ├── orchestrator.py  # Центральный координатор сервисов
│   └── use_cases/       # Стратегии (Summary, Shopping, Planner, Communication)
├── infrastructure/      # Внешние зависимости
│   ├── ai_providers/    # AI адаптеры (OpenRouter)
│   ├── logging_service.py
│   └── review_parser.py # Парсер отзывов с маркетплейсов
├── handlers/            # Обработчики команд и сообщений
├── keyboards/           # Динамические клавиатуры Telegram
├── bot.py               # Точка входа
├── requirements.txt     # Фиксированные зависимости
└── Dockerfile
```

Подробная архитектура: [ARCHITECTURE.md](ARCHITECTURE.md)

## 🚀 Быстрый старт

### 1. Установка

```bash
cd Dee_Buddy_bot

# Создаем виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac

# Устанавливаем зависимости
pip install -r requirements.txt
```

### 2. Настройка

```bash
# Создаем .env файл
cp .env.example .env

# Редактируем .env — указываем токены
```

### 3. Запуск

```bash
python bot.py
```

### 4. Docker

```bash
docker build -t deepbuddy .
docker run -d --env-file .env deepbuddy
```

## 📝 Конфигурация

Создайте файл `.env`:

```env
# Telegram Bot токен (получить у @BotFather)
TELEGRAM_BOT_TOKEN=your_token_here

# AI провайдер (поддерживается openrouter)
AI_PROVIDER=openrouter

# API ключ OpenRouter (https://openrouter.ai)
AI_API_KEY=your_openrouter_api_key

# Модель (auto для автовыбора)
AI_MODEL=auto

# Автовыбор модели
AI_AUTO_SELECT=true

# Параметры генерации
AI_TEMPERATURE=0.5
AI_MAX_TOKENS=2000

# Отладка
DEBUG=false
LOG_LEVEL=INFO
```

## 🔧 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Запуск бота, показать меню |
| `/menu` | Показать главное меню |
| `/help` | Показать справку |
| `/status` | Показать статус бота |
| `/cancel` | Отменить текущее действие |

## 🧩 Расширение функционала

### Добавление новой услуги

1. Создайте Use Case в `core/use_cases/new_feature.py`:
```python
from .base import BaseUseCase

class NewFeatureUseCase(BaseUseCase):
    service_key = "new_feature"
    service_name = "📌 Новая функция"
    input_prompt = "Введите данные:"
    
    def build_system_prompt(self, user_input: str = "") -> str:
        return "Ваш system prompt..."
    
    def build_user_message(self, user_input: str) -> str:
        return user_input
```

2. Зарегистрируйте в `core/orchestrator.py` в `_register_services()`:
```python
"new_feature": ServiceInfo(
    key="new_feature",
    name="📌 Новая функция",
    input_prompt="Введите данные:",
    use_case_class=NewFeatureUseCase
)
```

3. Клавиатура обновится автоматически!

## 📄 Лицензия

MIT License — используйте свободно!

---

**Made with ❤️ by DeepBuddy Team**
