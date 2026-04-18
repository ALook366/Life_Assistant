# DeepBuddy Dockerfile
# Оптимизированный образ для Python Telegram Bot

FROM python:3.11-slim

# Метаданные
LABEL maintainer="DeepBuddy Team"
LABEL description="Telegram Bot with AI integration"

# Переменные окружения
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1

# Рабочая директория
WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Копирование зависимостей
COPY requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода приложения
COPY . .

# Создание файла .env из примера (если не существует)
RUN if [ ! -f .env ]; then \
    cp .env.example .env; \
    fi

# Создание директории для логов
RUN mkdir -p /app/logs

# Открытие порта (если нужен веб-интерфейс)
EXPOSE 8080

# Запуск бота
CMD ["python", "bot.py"]
