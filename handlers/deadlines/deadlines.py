from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from DataBase.db import DataBase
from datetime import datetime

router = Router()
db = DataBase()

async def get_time_left(due_date_str, local_id, tg_id):
    due_date = datetime.strptime(due_date_str, "%Y-%m-%d %H:%M")
    now = datetime.now()

    delta = due_date - now

    if delta.total_seconds() < 0:
        await db.update_status_missed_from_deadlines(local_id, tg_id)
        return f"<b>⚠️ДЕДЛАЙН ПРОСРОЧЕН!⚠️</b>"

    days = delta.days
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60

    parts = []
    if days > 0: parts.append(f"{days} дн.")
    if hours > 0: parts.append(f"{hours} ч.")
    if minutes > 0: parts.append(f"{minutes} мин.")

    if not parts:
        return "Меньше минуты"

    return " ".join(parts)

def get_deadlines_inline_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard = [
        [InlineKeyboardButton(text="➕ Добавить дедлайн", callback_data="add_deadline")],
        [InlineKeyboardButton(text="☑️ Закончить дедлайн", callback_data="remove_deadline")]
    ])

    return keyboard

@router.message(Command("deadlines"))
@router.message(F.text.lower() == "⏰дедлайны")
async def show_deadlines_panel(message: Message):

    deadlines = await db.get_deadlines(message.from_user.id)

    if deadlines:
        text = "<b>📝Ваши дедлайны:</b>\n\n"
        for local_id, title, desc, created_at, due_date in deadlines:
            delta = await get_time_left(due_date, local_id, message.from_user.id)
            text += f"<b>📌 Дедлайн №{local_id}</b>\n<b>🔹 Заголовок:</b> {title}\n<b>📄 Описание:</b> {desc}\n<b>⏰ Дата и время начала дедлайна:</b> {created_at[:-3]}\n<b>⏰ Дата и время конца дедлайна:</b> {due_date}\n<b>⏳ До конца дедлайна осталось:</b> {delta}\n\n"
    else:
        text = "У вас пока что нет дедлайнов.\nЧтобы добавить новый дедлайн, воспользуйтесь кнопкой ниже!"

    await message.answer(f"<b>⏰МЕНЮ ДЕДЛАЙНОВ⏰</b>\n\n{text}",
                         parse_mode="HTML",
                         reply_markup=get_deadlines_inline_keyboard())