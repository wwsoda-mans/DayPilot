from datetime import date
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.planner import make_day_plan
from services.schedule_parser import weekday_name

router = Router()


@router.message(Command("plan"))
async def make_plan(message: Message):
    items = make_day_plan(message.from_user.id, date.today())
    if not items:
        await message.answer(
            "Пока нечего планировать. Добавь задачи через /add "
            "и настрой расписание через /schedule."
        )
        return

    lines = ["🧠 План на сегодня:\n"]
    for item in items:
        if item.get("unscheduled"):
            lines.append(f"⚠️ Не удалось разместить: {item['title']}")
        else:
            label = "Занято" if item.get("busy") else item["title"]
            lines.append(f"{item['start']}–{item['end']} — {label}")

    await message.answer("\n".join(lines))
