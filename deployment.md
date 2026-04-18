# Руководство по деплою DeepBuddy

## Содержание

1. [Подготовка](#1-подготовка)
2. [Вариант 0: Локальный запуск](#вариант-0-локальный-запуск-на-своём-пк)
3. [Вариант 1: Docker](#вариант-1-docker-рекомендуется)
4. [Вариант 2: Виртуальный сервер (VPS)](#вариант-2-виртуальный-сервер-vps)
5. [Вариант 3: Railway](#вариант-3-railway)
6. [Вариант 4: Render](#вариант-4-render)
7. [Вариант 5: PythonAnywhere](#вариант-5-pythonanywhere)
8. [После деплоя](#после-деплоя)
9. [Мониторинг и логи](#мониторинг-и-логи)
10. [Обновление бота](#обновление-бота)

---

## 1. Подготовка

### 1.1 Получение токена Telegram бота

1. Откройте Telegram
2. Найдите бота **@BotFather**
3. Отправьте команду `/newbot`
4. Введите имя бота (например, `DeepBuddy`)
5. Введите username бота (должен оканчиваться на `bot`, например, `my_deepbuddy_bot`)
6. **Сохраните токен** — он понадобится позже

### 1.2 Получение API ключа OpenRouter

1. Зарегистрируйтесь на [openrouter.ai](https://openrouter.ai)
2. Перейдите в раздел **API Keys**
3. Нажмите **Create New Key**
4. Скопируйте ключ (он покажется только один раз!)

### 1.3 Подготовка проекта локально

```bash
# Клонируйте репозиторий
git clone <ваш_репозиторий>
cd deepbuddy

# Скопируйте .env.example в .env
cp .env.example .env
```

Отредактируйте `.env`:

```env
TELEGRAM_BOT_TOKEN=ваш_токен_от_botfather
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ_openrouter
AI_MODEL=auto
AI_AUTO_SELECT=true
```

---

## Вариант 0: Локальный запуск (на своём ПК)

Это самый простой способ запустить бота для тестирования.

### Требования

- Python 3.11+
- Windows / macOS / Linux

### Шаг 1: Скачайте проект

Скачайте файлы проекта любым способом:

- Через git: `git clone <репозиторий>`
- Или скачайте ZIP архив

### Шаг 2: Создайте файл .env

**Обязательно нужно создать файл `.env`** (не `.env.example`!). Это можно сделать:

#### Способ А: Ручное создание

1. В корне проекта создайте текстовый файл
2. Переименуйте его в `.env`
3. Вставьте содержимое:

```env
TELEGRAM_BOT_TOKEN=ваш_токен_от_botfather
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ_от_openrouter
AI_MODEL=auto
AI_AUTO_SELECT=true
AI_TEMPERATURE=0.5
AI_MAX_TOKENS=2000
DEBUG=false
LOG_LEVEL=INFO
```

**Важно заменить:**
- `ваш_токен_от_botfather` — токен от @BotFather
- `ваш_ключ_от_openrouter` — ключ от OpenRouter

#### Способ Б: Копирование .env.example

```bash
# Скопируйте файл
cp .env.example .env

# Отредактируйте
notepad .env        # Windows
nano .env          # Linux/Mac
```

### Шаг 3: Установите зависимости

```bash
# Windows (в командной строке)
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt

# Linux/Mac (в терминале)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Шаг 4: Запустите бота

```bash
# Активируйте виртуальное окружение (если ещё не активно)

# Windows
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate

# Запуск
python bot.py
```

### Шаг 5: Проверка

1. Откройте Telegram
2. Найдите бота по username (который вы указали при создании)
3. Отправьте `/start`

### Если бот не запускается

**Ошибка: "Не удается найти файл .env"**
```bash
# Проверьте, что файл существует
dir .env           # Windows
ls -la .env       # Linux/Mac
```

**Ошибка: "API ключ не настроен"**
- Проверьте, что в `.env` указаны правильные ключи
- Не используйте пробелы вокруг `=`

**Ошибка: "Telegram токен не настроен"**
- Убедитесь, что `TELEGRAM_BOT_TOKEN` заполнен

---

## Вариант 1: Docker (рекомендуется)

### Требования

- Docker
- Docker Compose (или только Docker)

### Шаг 1: Установка Docker

#### Windows/macOS

Скачайте Docker Desktop с https://www.docker.com/products/docker-desktop

#### Linux (Ubuntu)

```bash
# Обновление пакетов
sudo apt update
sudo apt install apt-transport-https ca-certificates curl software-properties-common

# Добавление Docker GPG ключа
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Добавление репозитория
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка Docker
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io

# Запуск Docker
sudo systemctl start docker
sudo systemctl enable docker
```

### Шаг 2: Настройка Docker

Убедитесь, что в корне проекта есть:

- `Dockerfile` — есть в проекте ✅
- `docker-compose.yml` — есть в проекте ✅
- `.env` — нужно создать

### Шаг 3: Запуск

```bash
# Запуск через docker-compose
docker-compose up -d

# Или сборка и запуск отдельно
docker build -t deepbuddy .
docker run -d --env-file .env deepbuddy
```

### Шаг 4: Проверка

```bash
# Посмотреть логи
docker-compose logs -f

# Посмотреть статус
docker-compose ps
```

---

## Вариант 2: Виртуальный сервер (VPS)

### Требования

- VPS с Ubuntu 20.04+ / Debian 11+
- Минимум 1 GB RAM
- SSH доступ

### Шаг 1: Подключение к серверу

```bash
ssh root@your_server_ip
```

### Шаг 2: Установка Python

```bash
# Обновление пакетов
apt update && apt upgrade -y

# Установка Python и pip
apt install python3 python3-pip python3-venv git -y

# Проверка
python3 --version
pip3 --version
```

### Шаг 3: Установка зависимостей

```bash
# Создание директории проекта
mkdir -p /opt/deepbuddy
cd /opt/deepbuddy

# Клонирование проекта (или загрузка файлов)
git clone <ваш_репозиторий> .

# Создание виртуального окружения
python3 -m venv venv

# Активация
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt

# Создание .env файла
nano .env
```

Вставьте содержимое `.env`:

```env
TELEGRAM_BOT_TOKEN=ваш_токен
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ
AI_MODEL=auto
```

Сохраните: `Ctrl+O`, `Enter`, `Ctrl+X`

### Шаг 4: Тестовый запуск

```bash
# Запуск в фоновом режиме
python3 bot.py &

# Проверка
ps aux | grep bot.py
```

### Шаг 5: Настройка systemd (автозапуск)

Создайте сервис:

```bash
nano /etc/systemd/system/deepbuddy.service
```

Вставьте:

```ini
[Unit]
Description=DeepBuddy Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/deepbuddy
Environment="PATH=/opt/deepbuddy/venv/bin"
ExecStart=/opt/deepbuddy/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запустите сервис:

```bash
# Перезагрузка systemd
systemctl daemon-reload

# Запуск
systemctl start deepbuddy

# Автозапуск при загрузке
systemctl enable deepbuddy

# Статус
systemctl status deepbuddy

# Логи
journalctl -u deepbuddy -f
```

---

## Вариант 3: Railway

### Шаг 1: Подготовка

1. Зарегистрируйтесь на [railway.app](https://railway.app)
2. Создайте новый проект
3. Подключите GitHub репозиторий

### Шаг 2: Настройка переменных

В Railway добавьте переменные окружения:

```
TELEGRAM_BOT_TOKEN=ваш_токен
AI_PROVIDER=openrouter
AI_API_KEY=ваш_ключ
AI_MODEL=auto
```

### Шаг 3: Настройка railway.json

Создайте `railway.json`:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS_PYTHON_POETRY"
  },
  "deploy": {
    "numReplicas": 1,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Шаг 4: Деплой

Нажмите **Deploy** в Railway.

---

## Вариант 4: Render

### Шаг 1: Подготовка

1. Зарегистрируйтесь на [render.com](https://render.com)
2. Создайте новый Web Service

### Шаг 2: Настройка

- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python bot.py`

### Шаг 3: Переменные

Добавьте те же переменные, что и для Docker.

### Шаг 4: Деплой

Нажмите **Create Web Service**.

---

## Вариант 5: PythonAnywhere

### Ограничения

- Бесплатный план имеет ограничения
- Только Python 3.8-3.10
- Нет постоянной работы (запускается каждые 3 месяца)

### Шаг 1: Регистрация

Зарегистрируйтесь на [pythonanywhere.com](https://www.pythonanywhere.com)

### Шаг 2: Загрузка файлов

1. Перейдите в **Files**
2. Создайте папку `deepbuddy`
3. Загрузите все файлы проекта

### Шаг 3: Создание virtualenv

Откройте Bash консоль и выполните:

```bash
mkvirtualenv deepbuddy --python=/usr/bin/python3.11
workon deepbuddy
pip install -r requirements.txt
```

### Шаг 4: Настройка .env

Создайте файл `.env` в папке бота.

### Шаг 5: Запуск

В PythonAnywhere перейдите в **Tasks** и запланируйте запуск.

---

## После деплоя

### Проверка работы бота

1. Откройте Telegram
2. Найдите вашего бота по username
3. Отправьте `/start`

### Тестирование функций

| Команда | Ожидаемый ответ |
|---------|-----------------|
| `/start` | Приветствие с меню |
| 💡 Суть текста | Запрос текста для анализа |
| 🛒 Стоит ли покупать? | Запрос названия товара |
| 🗓️ План действий | Запрос описания задачи |
| 🧠 Как сказать? | Запрос описания ситуации |

---

## Мониторинг и логи

### Локальный сервер

```bash
# Docker
docker-compose logs -f

# Systemd
journalctl -u deepbuddy -f

# Напрямую
tail -f logs/bot.log
```

### Проверка статуса

```bash
# Docker
docker-compose ps

# Systemd
systemctl status deepbuddy
```

---

## Обновление бота

### Docker

```bash
# Остановка
docker-compose down

# Обновление кода
git pull

# Пересборка
docker-compose build

# Запуск
docker-compose up -d
```

### Systemd

```bash
cd /opt/deepbuddy

# Остановка
systemctl stop deepbuddy

# Обновление
git pull

# Переустановка зависимостей
source venv/bin/activate
pip install -r requirements.txt

# Запуск
systemctl start deepbuddy
```

---

## Частые проблемы

### Бот не отвечает

1. Проверьте токен
2. Проверьте API ключ
3. Проверьте логи

### Ошибка "Connection refused"

```bash
# Проверьте порты
netstat -tulpn | grep python
```

### Бот падает с ошибкой памяти

- Увеличьте RAM сервера
- Уменьшите `AI_MAX_TOKENS` в .env

---

## Быстрые команды

```bash
# Docker
docker-compose up -d          # Запуск
docker-compose down           # Остановка
docker-compose logs -f        # Логи
docker-compose restart        # Перезапуск

# Systemd
systemctl start deepbuddy     # Запуск
systemctl stop deepbuddy      # Остановка
systemctl restart deepbuddy  # Перезапуск
journalctl -u deepbuddy -f    # Логи

# Проверка
curl http://localhost:8080    # Если есть веб-интерфейс
```
