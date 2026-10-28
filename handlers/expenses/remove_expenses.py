from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from DataBase.db import DataBase
from Forms.remove_expenses_form import Remove_Expenses_Form
from aiogram.fsm.context import FSMContext
from handlers.expenses.expenses import show_expenses_panel

router = Router()
db = DataBase()

@router.callback_query(F.data == "remove_expenses")
async def process_remove_expenses(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите номер панели расходов, которую хотите удалить")
    await state.set_state(Remove_Expenses_Form.num)

@router.message(Remove_Expenses_Form.num)
async def process_expenses_num(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    await state.update_data(num = int(text))

    data = await state.get_data()
    num = data["num"]

    await state.clear()

    if await db.remove_expenses(num, message.from_user.id):
        await message.answer(f"✅ Панель расходов №{num} удалена")

        await show_expenses_panel(message)
    else:
        await message.answer("❌ Панель расходов не найдена")