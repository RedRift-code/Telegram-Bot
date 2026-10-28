import asyncio
from aiogram import Bot, Dispatcher
from handlers.__init__ import routers
from DataBase.db import DataBase

BOT_TOKEN = "8415542546:AAFMyYDwfLwOIaRd4HCpAdrm1NlMBtcs6X4"

dp = Dispatcher()
db = DataBase()

for router in routers:
    dp.include_router(router)
    
async def main():
    await db.init_db()

    bot = Bot(token = BOT_TOKEN)

    print("START")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main()) 