from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from DataBase.db import DataBase
from Forms.add_deadline_form import Add_Deadline_Form
from aiogram.fsm.context import FSMContext
from datetime import datetime
from handlers.deadlines.deadlines import show_deadlines_panel

router = Router()
db = DataBase()

def is_not_valid_datetime(text):
    try:
        datetime.strptime(text, "%Y-%m-%d %H:%M")
        return False
    except ValueError:
        return True

@router.callback_query(F.data == "add_deadline")
async def process_add_deadline(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    await callback.message.answer("Введите заголовок для вашего дедлайна")
    await state.set_state(Add_Deadline_Form.title)

@router.message(Add_Deadline_Form.title)
async def process_deadline_title(message: Message, state: FSMContext):
    await state.update_data(title = message.text)

    await message.answer("Введите описание для вашего дедлайна")
    await state.set_state(Add_Deadline_Form.description)

@router.message(Add_Deadline_Form.description)
async def process_deadline_description(message: Message, state: FSMContext):
    await state.update_data(description = message.text)

    await message.answer("Введите время окончание вашего дедлайна\n\n"
                         "<b>❕Формат даты окончания❕:</b>\n"
                         "[ГОД]-[МЕСЯЦ]-[ДЕНЬ] [ЧАС]:[МИНУТЫ]\n\n"
                         "<b>🔘Пример🔘</b>:\n"
                         "2026-09-12 18:30\n"
                         "(12 сентября 2026 года в 18:30)",
                         parse_mode="HTML")
    await state.set_state(Add_Deadline_Form.due_date)

@router.message(Add_Deadline_Form.due_date)
async def process_deadline_due_data(message: Message, state: FSMContext):
    text = message.text

    if is_not_valid_datetime(text):
        await message.answer("❌ Неверный формат!\n\n❗️ Попробуйте снова ❗️")
        return

    await state.update_data(due_date = text)

    data = await state.get_data()

    title = data["title"]
    desc = data["description"]
    due_date = data["due_date"]

    await state.clear()

    await db.add_deadline(message.from_user.id, title, desc, due_date)
    await db.update_data_statistics("number_of_deadlines", message.from_user.id)

    await message.answer("✅ Дедлайн успешно добавлен!")

    await show_deadlines_panel(message)