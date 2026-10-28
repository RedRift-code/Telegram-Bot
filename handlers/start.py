from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from DataBase.db import DataBase

def get_menu_reply_keyboard():
    keyboard = ReplyKeyboardMarkup(keyboard = [
        [KeyboardButton(text="📋Задачи"), KeyboardButton(text="⏰Дедлайны")],
        [KeyboardButton(text="💸Расходы")],
        [KeyboardButton(text="📊Статистика"), KeyboardButton(text="ℹ️О боте")]
    ])

    return keyboard

router = Router()

db = DataBase()

@router.message(Command("start"))
async def start(message: Message):
    tg_id = message.from_user.id
    if await db.user_is_not_reg(tg_id):
        await db.add_user(tg_id, message.from_user.full_name, message.date)
    await message.answer("❗️Добро пожаловать в Трекер Задач!❗️\n"
                         "🔻Ниже представлено меню бота!🔻\n\n"
                         "‼️Перед началом использования рекомедуется перейти во кладку \"ℹ️О боте\". "
                         "Также получить информацию можно использовав команду: /about‼️",
                         reply_markup = get_menu_reply_keyboard())

@router.message(Command("users"))
async def users(message: Message):
    await db.get_users()
    await message.answer("DONE")

@router.message(Command("clear"))
async def clear(message: Message):
    await db.clear_db()
    await message.answer("DONE")