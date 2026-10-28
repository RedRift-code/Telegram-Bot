from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

@router.message(Command("about"))
@router.message(F.text.lower() == "ℹ️о боте")
async def process_about(message: Message):
    await message.answer("<b>ℹ️О БОТЕℹ️</b>\n\n"
                         "<b>🔴Основная информация🔴:</b>\n"
                         "Бот создан для удобного отслеживания ваших задач и дедлайнов. Меню представляет из себя клавиатуру, содержащую все функции бота. Также в боте есть команды, для замены основного меню.\n\n"
                         "<b>📃Команды📃:</b>\n"
                         "/about - О боте.\n"
                         "/tasks - Панель задач.\n"
                         "/deadlines - Панель дедлайнов.\n"
                         "/expenses - Панель расходов.\n"
                         "/statistics - Общая статиска активности.\n\n"
                         "<b>♦️Дополнительная информация о функционале♦️:</b>\n"
                         "🔸 1. Задачи в боте сортируется по приоритету: от высокого(1) к низкому(3).\n"
                         "🔸 2. Дедлайны в боте сортируются по времени до его конца: выше тот, у кого ближе дата конца.",
                         parse_mode = "HTML")