from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from DataBase.db import DataBase
from Forms.remove_deadline_form import Remove_Deadline_Form
from aiogram.fsm.context import FSMContext
from handlers.deadlines.deadlines import show_deadlines_panel

router = Router()
db = DataBase()

@router.callback_query(F.data == "remove_deadline")
async def process_remove_deadline(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите номер дедлайна, который хотите завершить")
    await state.set_state(Remove_Deadline_Form.num)

@router.message(Remove_Deadline_Form.num)
async def process_num(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    await state.update_data(num = int(text))
    data = await state.get_data()
    num = data["num"]
    await state.clear()

    tg_id = message.from_user.id

    data_is_find, is_missed = await db.remove_deadline(num, tg_id)

    if data_is_find:
        await message.answer(f"✅ Дедлайн №{num} завершен")

        await show_deadlines_panel(message)

        if is_missed:
            await db.update_data_statistics("number_of_missed_deadlines", tg_id)
        else:
            await db.update_data_statistics("number_of_deadlines_completed", tg_id)
    else:
        await message.answer(f"❌ Дедлайн не найден")