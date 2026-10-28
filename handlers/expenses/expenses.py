from aiogram import Router, F
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton
    )
from aiogram.filters import Command
from DataBase.db import DataBase

router = Router()
db = DataBase()

def get_expenses_inline_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Редактировать расходы", callback_data="edit_expenses")],
        [InlineKeyboardButton(text="Добавить расходы", callback_data="add_expenses")],
        [InlineKeyboardButton(text="Удалить расходы", callback_data="remove_expenses")]
    ])

    return keyboard

@router.message(Command("expenses"))
@router.message(F.text.lower() == "💸расходы")
async def show_expenses_panel(message: Message):
    info_expenses = await db.get_all_info_from_expenses(message.from_user.id)

    if info_expenses:
        text = "<b>📝Ваши расходы:</b>\n\n"
        for local_id, title, limit, balance in info_expenses:
            warn_text = ""
            if balance > limit:
                warn_text += "\n<b>⚠️ВЫ ПРЕВЫСИЛИ ЛИМИТ!⚠️</b>"
            text += f"<b>📌 Панель расходов №{local_id}</b>\n<b>🔹 Заголовок:</b> {title}\n💵 <b>Баланс/Лимит:</b> {balance}/{limit}{warn_text}\n\n"
    else:
        text = "У вас пока что нет расходов.\nЧтобы добавить новые расходы, воспользуйтесь кнопкой ниже!"

    await message.answer(f"<b>💸МЕНЮ РАСХОДОВ💸</b>\n\n{text}",
                         parse_mode = "HTML",
                         reply_markup = get_expenses_inline_keyboard())