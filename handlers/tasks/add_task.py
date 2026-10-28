import aiosqlite
from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton
)
from DataBase.db import DataBase
from Forms.add_task_form import Add_Task_Form
from aiogram.fsm.context import FSMContext
from handlers.start import get_menu_reply_keyboard
from handlers.tasks.tasks import show_tasks_panel

router = Router()
db = DataBase()

def get_priority_task_reply_keyboard():
    keyboard = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text = "1"),
         KeyboardButton(text = "2"),
         KeyboardButton(text = "3")]
    ])

    return keyboard

@router.callback_query(F.data == "add_task")
async def process_add_task(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("Введите заголовок для вашей задачи")
    await state.set_state(Add_Task_Form.title)

@router.message(Add_Task_Form.title)
async def process_task_title(message: Message, state: FSMContext):
    await state.update_data(title = message.text)

    await message.answer("Введите описание для вашей задачи")
    await state.set_state(Add_Task_Form.description)

@router.message(Add_Task_Form.description)
async def process_task_desc(message: Message, state: FSMContext):
    await state.update_data(description = message.text)

    await message.answer("Установите приоритет для вашей задачи",
                         reply_markup = get_priority_task_reply_keyboard())
    await state.set_state(Add_Task_Form.priority)

@router.message(Add_Task_Form.priority)
async def process_task_pr(message: Message, state: FSMContext):
    text = message.text
    if text not in ("1", "2", "3"):
        await message.answer("⚠️ Приоритет должен быть цифрой от 1 до 3!")
        return

    await state.update_data(priority = int(text))

    await process_data(message, state)

async def process_data(message: Message, state: FSMContext):
    data = await state.get_data()

    title = data["title"]
    desc = data["description"]
    pr = data["priority"]

    await state.clear()

    await db.add_task(message.from_user.id, title, desc, pr)
    await db.update_data_statistics("number_of_tasks", message.from_user.id)

    await message.answer("✅ Задача успешно добавлена!",
                         reply_markup = get_menu_reply_keyboard())

    await show_tasks_panel(message)