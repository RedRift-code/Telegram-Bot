from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from DataBase.db import DataBase
from Forms.remove_task_form import Remove_Task_Form
from handlers.tasks.tasks import show_tasks_panel

router = Router()
db = DataBase()

@router.callback_query(F.data == "remove_task")
async def process_remove_task(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите номер задачи, которую хотите завершить")

    await state.set_state(Remove_Task_Form.num)

@router.message(Remove_Task_Form.num)
async def process_num(message: Message, state: FSMContext):
    text = message.text

    if not text.isdigit():
        await message.answer("⚠️ Введите число!")
        return

    await state.update_data(num = int(message.text))
    data = await state.get_data()
    num = data["num"]
    await state.clear()

    if await db.remove_task(num, message.from_user.id):
        await db.update_data_statistics("number_of_completed_tasks", message.from_user.id)
        await message.answer(f"✅ Задача №{num} завершена!")

        await show_tasks_panel(message)
    else:
        await message.answer(f"❌ Задача не найдена")

