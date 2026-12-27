
import os
import sqlite3
import random
from datetime import time
from zoneinfo import ZoneInfo

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.environ["BOT_TOKEN"]

APP_URL = "https://t.me/Polinak81p_bot/Polyachka813"
TZ = ZoneInfo("Europe/Kaliningrad")
DB_PATH = os.getenv("DB_PATH", "/data/polina.db")

MORNING = [
    "Доброе утро, Полина! ❤️ Пусть твой день будет таким же прекрасным, как ты.",
    "Просыпайся, солнышко! ☀️ Кто-то уже желает тебе улыбаться сегодня.",
    "Доброе утро! Помни, что ты очень дорога одному человеку. 💗",
]

AFTERNOON = [
    "Полина, просто напоминаю: ты невероятная. ❤️",
    "Надеюсь, твой день проходит хорошо. Посылаю тебе немного любви! 💕",
    "Маленькое напоминание посреди дня: ты делаешь чей-то мир лучше.",
]

EVENING = [
    "Спокойной ночи, Полина! 🌙 Пусть тебе приснятся самые красивые сны.",
    "День заканчивается, а ты всё так же остаёшься чьим-то любимым человеком. ❤️",
    "Отдыхай, солнышко. Завтра будет новый прекрасный день. 💗",
]


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                chat_id INTEGER PRIMARY KEY
            )
        """)


def get_users():
    with sqlite3.connect(DB_PATH) as db:
        return [row[0] for row in db.execute("SELECT chat_id FROM users")]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            "INSERT OR IGNORE INTO users (chat_id) VALUES (?)",
            (chat_id,)
        )

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "❤️ Открыть секретное послание",
            web_app={"url": APP_URL}
        )
    ]])

    await update.message.reply_text(
        "Привет, Полина! ❤️\n\n"
        "Для тебя приготовлено кое-что особенное.\n"
        "Я буду иногда напоминать тебе, насколько ты прекрасна. 💗",
        reply_markup=keyboard
    )


async def send_daily(context: ContextTypes.DEFAULT_TYPE):
    messages = context.job.data

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "Открыть послание ❤️",
            web_app={"url": APP_URL}
        )
    ]])

    for chat_id in get_users():
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=random.choice(messages),
                reply_markup=keyboard
            )
        except Exception as error:
            print(f"Не удалось отправить сообщение {chat_id}: {error}")


async def post_init(application: Application):
    application.job_queue.run_daily(
        send_daily,
        time=time(hour=7, minute=0, tzinfo=TZ),
        data=MORNING,
        name="morning"
    )

    application.job_queue.run_daily(
        send_daily,
        time=time(hour=13, minute=0, tzinfo=TZ),
        data=AFTERNOON,
        name="afternoon"
    )

    application.job_queue.run_daily(
        send_daily,
        time=time(hour=21, minute=0, tzinfo=TZ),
        data=EVENING,
        name="evening"
    )


def main():
    init_db()

    application = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .build()
    )

    application.add_handler(CommandHandler("start", start))

    print("Бот запущен!")
    application.run_polling()


if __name__ == "__main__":
    main()
