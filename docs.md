# DeepBuddy — Полная документация

## Содержание

1. [Введение](#введение)
2. [Установка и запуск](#установка-и-запуск)
3. [Архитектура проекта](#архитектура-проекта)
4. [Конфигурация](#конфигурация)
5. [Модули и компоненты](#модули-и-компоненты)
6. [AI Провайдеры](#ai-провайдеры)
7. [Расширение функционала](#расширение-функционала)
8. [Устранение проблем](#устранение-проблем)

---

## Введение

**DeepBuddy** — это интеллектуальный Telegram-бот, который помогает пользователям решать повседневные задачи с помощью AI. Бот построен по принципам модульной архитектуры и поддерживает AI-провайдер OpenRouter с автовыбором модели.

### Основные функции

| Функция | Описание | Ключ |
|---------|----------|------|
| 💡 **Summarize Text** | Сжатие текста и файлов до ключевых фактов | `summary` |
| 🛒 **Should I Buy?** | Анализ товаров и услуг: отзывы, плюсы/минусы, рекомендации | `shopping` |
| 🗓️ **Action Plan** | Декомпозиция задачи в пошаговый план | `planner` |
| 🧠 **How to Say?** | Скрипты для сложных диалогов и критических ситуаций | `communication` |

---

## Установка и запуск

### Требования

- Python 3.11+
- Telegram Bot Token (от @BotFather)
- API ключ OpenRouter (https://openrouter.ai)

### Шаг 1: Клонирование

```bash
git clone <репозиторий>
cd Dee_Buddy_bot
```

### Шаг 2: Виртуальное окружение

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac
```

### Шаг 3: Зависимости

```bash
pip install -r requirements.txt
```

### Шаг 4: Конфигурация

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
TELEGRAM_BOT_TOKEN=ваш_токен_бота
AI_PROVIDER=openrouter
AI_API_KEY=ваш_openrouter_api_key
AI_MODEL=auto
AI_AUTO_SELECT=true
```

### Шаг 5: Запуск

```bash
python bot.py
```

### Docker

```bash
docker build -t deepbuddy .
docker run -d --env-file .env deepbuddy
```

---

## Архитектура проекта

Проект построен по принципу **Clean Architecture** с четким разделением слоёв:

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
└── requirements.txt     # Фиксированные зависимости
```

### Слои архитектуры

| Слой | Назначение | Пример |
|------|------------|--------|
| **Presentation** | Взаимодействие с Telegram | `handlers/`, `keyboards/` |
| **Application** | Бизнес-логика | `core/orchestrator.py`, `core/use_cases/` |
| **Infrastructure** | Внешние сервисы | `infrastructure/ai_providers/`, `infrastructure/review_parser.py` |

### Используемые паттерны

| Паттерн | Местоположение | Назначение |
|---------|----------------|------------|
| **Strategy** | `core/use_cases` | Каждая услуга — отдельный UseCase |
| **Adapter** | `infrastructure/ai_providers` | Унифицированный интерфейс для AI |
| **Factory** | `infrastructure/ai_providers/base.py` | Создание AI провайдеров |
| **Orchestrator** | `core/orchestrator.py` | Координация сервисов и запросов |
| **Singleton** | `core/orchestrator.py`, `config/config.py` | Глобальные экземпляры |
| **FSM** | `handlers/commands.py` | Управление состояниями пользователя |

Подробная архитектура: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## Конфигурация

### Основные параметры (.env)

```env
# Telegram
TELEGRAM_BOT_TOKEN=токен_бота

# AI Провайдер (openrouter)
AI_PROVIDER=openrouter

# API ключ OpenRouter
AI_API_KEY=ваш_ключ

# Модель (auto для автовыбора)
AI_MODEL=auto

# Автовыбор модели (только для openrouter)
AI_AUTO_SELECT=true

# Параметры генерации
AI_TEMPERATURE=0.5
AI_MAX_TOKENS=2000

# Отладка
DEBUG=false
LOG_LEVEL=INFO
```

---

## Модули и компоненты

### 1. Конфигурация (`config/`)

#### `config/config.py`

Главный модуль конфигурации. Загружает настройки из переменных окружения.

**Классы:**
- `BotConfig` — конфигурация Telegram бота
- `AIProviderConfig` — конфигурация AI провайдера
- `AppConfig` — общая конфигурация приложения

**Функции:**
- `load_config()` — загружает конфигурацию из .env
- `get_config()` — возвращает глобальный экземпляр (singleton)

### 2. Инфраструктура (`infrastructure/`)

#### 2.1 AI Провайдеры (`infrastructure/ai_providers/`)

##### `base.py` — Базовые классы

- `AIRequest` — запрос к AI (system_prompt, user_message, temperature, max_tokens)
- `AIResponse` — ответ от AI (content, model, usage, raw_response)
- `AIBaseProvider` — абстрактный базовый класс провайдера
- `AIFactory` — фабрика для создания провайдеров
- `AIProviderError` — исключение для ошибок AI

##### `openrouter.py` — OpenRouter провайдер

Единственный поддерживаемый провайдер. Особенности:
- Автоматически выбирает лучшую доступную модель
- При недоступности модели пробует следующую
- Поддерживает множество бесплатных LLM
- Максимум 3 попытки при ошибках модели

#### 2.2 Логирование (`infrastructure/logging_service.py`)

- `setup_logging()` — настройка системы логирования
- `RequestLogger` — логирование запросов к AI
- `ServiceLogger` — логирование для сервисов

#### 2.3 Парсер отзывов (`infrastructure/review_parser.py`)

Асинхронный парсер отзывов с маркетплейсов:
- Wildberries, Ozon, Яндекс Маркет, 4pda, YouTube, Отзовик, IRecommend
- Параллельный парсинг с нескольких площадок
- Парсинг цен и скидок
- Кэширование результатов (1 час)

### 3. Ядро приложения (`core/`)

#### 3.1 Orchestrator (`core/orchestrator.py`)

Главный координатор приложения.

**Методы:**
- `process_request(service_key, user_input)` — обрабатывает запрос
- `get_service_info(key)` — информация об услуге
- `get_all_services()` — все доступные услуги
- `get_menu_items()` — пункты меню для клавиатуры
- `get_service_key_by_name(name)` — поиск ключа по названию
- `health_check()` — проверка работоспособности AI

#### 3.2 Use Cases (`core/use_cases/`)

| Класс | Функция | Описание |
|-------|---------|----------|
| `BaseUseCase` | — | Базовый класс для всех UseCase |
| `SummaryUseCase` | 💡 Summarize Text | Сжатие текста и файлов |
| `ShoppingUseCase` | 🛒 Should I Buy? | Анализ товаров с отзывами |
| `PlannerUseCase` | 🗓️ Action Plan | Пошаговый план действий |
| `CommunicationUseCase` | 🧠 How to Say? | Скрипты для диалогов |

### 4. Обработчики (`handlers/`)

#### 4.1 Команды (`handlers/commands.py`)

| Команда | Описание |
|---------|----------|
| `/start` | Запуск бота, показ меню |
| `/menu` | Показать меню |
| `/help` | Справка |
| `/status` | Статус бота |
| `/cancel` | Отмена действия |

**FSM Состояния:**
- `idle` — ожидание выбора услуги
- `waiting_for_input` — ожидание ввода данных

#### 4.2 Сообщения (`handlers/messages.py`)

- Обработка текстовых сообщений
- Обработка файлов (PDF, DOCX, TXT)
- Разбивка длинных сообщений (>4000 символов)
- Индикатор "печатает..."

### 5. Клавиатуры (`keyboards/`)

- `get_main_keyboard()` — главное меню (генерируется динамически из Orchestrator)
- `get_service_keyboard()` — кнопка возврата в меню
- `is_service_key(text)` — проверка, является ли текст ключом услуги

### 6. Точка входа (`bot.py`)

- Инициализация бота и Dispatcher
- Регистрация обработчиков
- Глобальный обработчик ошибок
- Graceful shutdown

---

## AI Провайдеры

### OpenRouter (рекомендуется)

```env
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ_openrouter
AI_MODEL=auto
AI_AUTO_SELECT=true
```

### Рекомендуемые бесплатные модели

1. `openrouter/auto` — автоматический выбор
2. `google/gemini-2.0-flash-exp:free`
3. `meta-llama/llama-3.2-11b-vision-instruct:free`
4. `qwen/qwen-2-vl-72b-instruct:free`

---

## Расширение функционала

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

### Добавление нового AI провайдера

1. Создайте класс в `infrastructure/ai_providers/new_provider.py`:

```python
from .base import AIBaseProvider, AIRequest, AIResponse

class NewProvider(AIBaseProvider):
    async def generate(self, request: AIRequest) -> AIResponse:
        # Ваша реализация
        pass
    
    def supports_streaming(self) -> bool:
        return True
```

2. Зарегистрируйте в `infrastructure/ai_providers/__init__.py`:

```python
from .new_provider import NewProvider
AIFactory.register("new_provider", NewProvider)
```

---

## Устранение проблем

### Ошибка "API ключ не настроен"

Убедитесь что в `.env` указан правильный ключ:
```env
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ
```

### Бот не отвечает

1. Проверьте токен бота в `.env`
2. Запустите с `DEBUG=true`
3. Проверьте логи в консоли

### Ошибка "model not found"

Для OpenRouter: модель недоступна, система автоматически пробует следующую.

### Ошибка при запуске

1. Убедитесь что все зависимости установлены: `pip install -r requirements.txt`
2. Проверьте синтаксис: `python -m py_compile bot.py`
3. Проверьте что `.env` файл существует и заполнен

---

## Структура файлов

```
DeepBuddy/
├── config/
│   ├── __init__.py
│   └── config.py          # Конфигурация
├── core/
│   ├── __init__.py
│   ├── orchestrator.py     # Координатор
│   └── use_cases/
│       ├── __init__.py
│       ├── base.py         # Базовый класс
│       ├── summary.py      # Суть текста
│       ├── shopping.py     # Анализ товаров
│       ├── planner.py      # Планирование
│       └── communication.py # Общение
├── infrastructure/
│   ├── __init__.py
│   ├── logging_service.py  # Логирование
│   ├── review_parser.py    # Парсер отзывов
│   └── ai_providers/
│       ├── __init__.py
│       ├── base.py         # Базовые классы
│       └── openrouter.py   # OpenRouter ⭐
├── handlers/
│   ├── __init__.py
│   ├── commands.py         # Команды
│   └── messages.py         # Сообщения
├── keyboards/
│   ├── __init__.py
│   └── main_menu.py        # Клавиатуры
├── bot.py                  # Точка входа
├── requirements.txt        # Зависимости
├── Dockerfile
├── .env.example
├── README.md
├── docs.md
└── ARCHITECTURE.md
```

---

## Лицензия

MIT License
