from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from DataBase.db import DataBase
from Forms.add_expenses_form import Add_Expenses_Form
from aiogram.fsm.context import FSMContext
from handlers.expenses.expenses import show_expenses_panel

router = Router()
db = DataBase()

@router.callback_query(F.data == "add_expenses")
async def process_add_expenses(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите заголовок для вкладки расходов")
    await state.set_state(Add_Expenses_Form.title)

@router.message(Add_Expenses_Form.title)
async def process_expenses_title(message: Message, state: FSMContext):
    await state.update_data(title = message.text)

    await message.answer("Введите лимит для вкладки расходов")
    await state.set_state(Add_Expenses_Form.limit)

@router.message(Add_Expenses_Form.limit)
async def process_limit_limit(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("Введите число!")
        return

    await state.update_data(limit = int(text))
    
    await message.answer("Введите количество уже потраченных средств для вкладки расходов")
    await state.set_state(Add_Expenses_Form.balance)

@router.message(Add_Expenses_Form.balance)
async def process_limit_limit(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("Введите число!")
        return

    await state.update_data(balance = int(text))

    data = await state.get_data()

    title = data["title"]
    limit = data["limit"]
    balance = data["balance"]

    await state.clear()

    await db.add_expenses(message.from_user.id, title, limit, balance)
    
    await message.answer("✅ Панель расходов успешно добавлена!")

    await show_expenses_panel(message)