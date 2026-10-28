from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from DataBase.db import DataBase

router = Router()
db = DataBase()

def get_tasks_inline_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить задачу", callback_data="add_task")],
        [InlineKeyboardButton(text="☑️ Завершить задачу", callback_data="remove_task")]
    ])

    return keyboard

@router.message(Command("tasks"))
@router.message(F.text.lower() == "📋задачи")
async def show_tasks_panel(message: Message):

    priority_emoji = {
        1: "🔴",
        2: "🟡",
        3: "🟢"
    }

    tasks = await db.get_tasks(message.from_user.id)

    if tasks:
        text = "<b>📝Ваши задачи:</b>\n\n"
        for local_id, title, desc, priority in tasks:
            text += f"<b>📌Задача №{local_id}</b> | {priority_emoji[priority]}{priority}\n<b>🔹 Заголовок:</b> {title}\n<b>📄 Описание:</b> {desc}\n\n"
    else:
        text = "У вас пока что нет задач.\nЧтобы добавить новую задачу, воспользуйтесь кнопкой ниже!"

    await message.answer(f"<b>📋МЕНЮ ЗАДАЧ📋</b>\n\n{text}",
                        parse_mode="HTML",
                        reply_markup=get_tasks_inline_keyboard())