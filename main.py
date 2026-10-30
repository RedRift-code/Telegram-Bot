import os
import asyncio
from threading import Thread
from flask import Flask

from aiogram import Bot, Dispatcher
from handlers.__init__ import routers
from DataBase.db import DataBase

BOT_TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()
db = DataBase()

for router in routers:
    dp.include_router(router)
    
async def main():
    await db.init_db()

    bot = Bot(token = BOT_TOKEN)

    print("START")
    await dp.start_polling(bot, handle_signals = False)

app = Flask(__name__)

@app.route("/")
@app.route("/health")
def health():
    return "ok", 200

if __name__ == "__main__":
    bot_thread = Thread(target=lambda: asyncio.run(main()))
    bot_thread.start()

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)