# 💈 BarberShop Bot

Телеграм-бот для приёма заказов барбершопа. Демо-проект для портфолио.

Бот позволяет:

- ✂️ Записаться на стрижку, бритьё или уход за бородой
- 📅 Выбрать удобные день, время и мастера
- 🔔 Получить напоминание перед визитом
- 📍 Узнать адрес и часы работы
- 🗂 Посмотреть и отменить свои записи

## 🛠 Стек

- [aiogram 3](https://docs.aiogram.dev/) — фреймворк для Telegram Bot API
- [APScheduler](https://apscheduler.readthedocs.io/) — планировщик напоминаний
- [aiosqlite](https://aiosqlite.omnilib.dev/) — хранение записей в SQLite
- Python 3.11+

## 🚀 Запуск

```bash
# 1. Создать и активировать виртуальное окружение
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Указать токен бота
copy .env.example .env        # затем впишите BOT_TOKEN от @BotFather

# 4. Запустить
python bot.py
```

## 📂 Структура

```
bot.py           точка входа, запуск polling
config.py        токен и данные салона (услуги, мастера, часы)
db.py            слой хранения записей (SQLite)
handlers/        обработчики
  common.py      меню, справка, «Мои записи»
  booking.py     пошаговый сценарий записи (FSM)
keyboards.py     inline-клавиатуры
callbacks.py     фабрики callback-данных
states.py        FSM-состояния
reminders.py     напоминания через APScheduler
texts.py         тексты сообщений
```

## ⚙️ Настройка

Услуги, мастеров, часы работы и адрес можно поменять в [`config.py`](config.py).
Время напоминания — параметр `REMINDER_MINUTES_BEFORE`.

## ℹ️ Примечание

Это учебный демо-проект. Записи хранятся локально в `barbershop.db`
и не связаны с реальным салоном.
