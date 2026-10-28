from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from DataBase.db import DataBase
from Forms.edit_expenses_form import Edit_Expenses_Form
from aiogram.fsm.context import FSMContext
from handlers.expenses.expenses import show_expenses_panel

router = Router()
db = DataBase()

def get_edit_inline_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Добавить к потраченным средствам", callback_data="add_balance")],
        [InlineKeyboardButton(text="Уменьшить потраченные средства", callback_data="subtract_balance")]
    ])

    return keyboard


@router.callback_query(F.data == "edit_expenses")
async def process_edit_expenses(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    info_expenses = await db.get_all_info_from_expenses(callback.from_user.id)

    if not info_expenses:
        await callback.message.answer("У вас еще нет активных панелей расходов")
        return

    await callback.message.answer("Введите номер панели расходов, которую хотите отредактировать")
    await state.set_state(Edit_Expenses_Form.num)

@router.message(Edit_Expenses_Form.num)
async def process_expenses_num(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    await state.update_data(num = int(text))

    data = await state.get_data()
    num = data["num"]

    await process_edit_panel_expenses(message, num, state)

async def process_edit_panel_expenses(message: Message, num: int, state: FSMContext):

    info_expenses = await db.get_one_info_from_expenses(num, message.from_user.id)

    if info_expenses:
        title, limit, balance = info_expenses
        await message.answer("<b>Выбранная панель:</b>\n\n"
                             f"<b>Панель расходов №{num}</b>\n<b>Заголовок:</b> {title}\n<b>Баланс/Лимит:</b> {balance}/{limit}",
                             parse_mode = "HTML",
                             reply_markup = get_edit_inline_keyboard())

        await state.update_data(balance = balance)
    else:
        await message.answer("❌ Панель расходов не найдена")

@router.callback_query(F.data == "add_balance")
async def process_add_balance(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите, на сколько хотите увеличить баланс")

    await state.set_state(Edit_Expenses_Form.add_to_the_balance)

@router.message(Edit_Expenses_Form.add_to_the_balance)
async def process_add_to_the_balance(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    if int(text) < 0:
            await message.answer("⚠️ Число не может быть меньше 0!")
            return

    await state.update_data(add_to_the_balance = int(text))

    data = await state.get_data()

    attb = data["add_to_the_balance"]
    num = data["num"]

    await state.clear()

    await db.update_balance_for_expenses(num, attb, message.from_user.id)

    await message.answer("✅ Баланс успешно обновлен!")

@router.callback_query(F.data == "subtract_balance")
async def process_add_balance(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите, на сколько хотите уменьшить баланс")

    await state.set_state(Edit_Expenses_Form.subtract_from_balance)

@router.message(Edit_Expenses_Form.subtract_from_balance)
async def process_subtract_from_balance(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    num = int(text)

    if num < 0:
        await message.answer("⚠️ Число не может быть меньше 0!")
        return

    data = await state.get_data()

    balance = data["balance"]

    if num > balance:
        await message.answer("⚠️ Ваш баланс не может быть отрицательным!")
        return

    await state.update_data(subtract_from_balance = num)

    data = await state.get_data()

    sfb = data["subtract_from_balance"]
    num = data["num"]

    await state.clear()

    await db.update_balance_for_expenses(num, -sfb, message.from_user.id)

    await message.answer("✅ Баланс успешно обновлен!")

    await show_expenses_panel(message)