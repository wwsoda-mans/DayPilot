import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from database import init_db
from handlers.tasks import router as tasks_router
from handlers.schedule import router as schedule_router
from handlers.general import router as general_router
from handlers.planner import router as planner_router
from scheduler import reminder_loop

logging.basicConfig(level=logging.INFO)


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не найден. Проверь файл .env")

    init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(general_router)
    dp.include_router(tasks_router)
    dp.include_router(schedule_router)
    dp.include_router(planner_router)

    reminder_job = asyncio.create_task(reminder_loop(bot))

    try:
        await dp.start_polling(bot)
    finally:
        reminder_job.cancel()
        try:
            await reminder_job
        except asyncio.CancelledError:
            pass
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
