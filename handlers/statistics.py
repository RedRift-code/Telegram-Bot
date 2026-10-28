from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from DataBase.db import DataBase

router = Router()
db = DataBase()

@router.message(Command("statistics"))
@router.message(F.text.lower() == "📊статистика")
async def process_statistics(message: Message):

    data = await db.get_statistics(message.from_user.id)

    num_of_tasks, num_of_comp_tasks, num_of_dl, num_of_dl_comp, num_of_mis_dl, num_od_exc_exp = data

    await message.answer("<b>📊СТАТИСИКА📊</b>\n\n"
                         "<b>📌ЗАДАЧИ📌</b>\n"
                         f"Всего было поставлено задач: {num_of_tasks}\n"
                         f"Завершено задач: {num_of_comp_tasks}\n\n"
                         "<b>⏰ДЕДЛАЙНЫ⏰</b>\n"
                         f"Всего было поставлено дедлайнов: {num_of_dl}\n"
                         f"Из них закончено в срок или досрочно: {num_of_dl_comp}\n"
                         f"Количество незаконченных в срок дедлайнов: {num_of_mis_dl}\n\n"
                         "<b>💸РАСХОДЫ💸</b>\n"
                         f"Количество раз превышения расходов: {num_od_exc_exp}",
                         parse_mode = "HTML")