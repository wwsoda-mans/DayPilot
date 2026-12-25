import asyncio
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from database import get_due_tasks, mark_reminded, get_timezone


async def reminder_loop(bot):
    while True:
        try:
            tasks = get_due_tasks()
            for task in tasks:
                task_id = task["id"]
                user_id = task["user_id"]
                title = task["title"]
                deadline = task["deadline"]

                try:
                    timezone_name = get_timezone(user_id)
                    user_tz = ZoneInfo(timezone_name)
                    task_time = datetime.strptime(
                        deadline, "%Y-%m-%d %H:%M"
                    ).replace(tzinfo=user_tz)

                    now = datetime.now(user_tz)
                    reminder_time = task_time - timedelta(minutes=30)

                    if reminder_time <= now < task_time:
                        await bot.send_message(
                            user_id,
                            f"🔔 Скоро дедлайн!\n\n"
                            f"Задача: {title}\n"
                            f"Время: {deadline}\n"
                            f"До дедлайна меньше 30 минут."
                        )
                        mark_reminded(task_id)

                    elif now >= task_time:
                        await bot.send_message(
                            user_id,
                            f"⚠️ Дедлайн задачи уже наступил:\n{title}\n"
                            f"Срок: {deadline}"
                        )
                        mark_reminded(task_id)

                except Exception as error:
                    print(f"Ошибка напоминания для задачи {task_id}: {error}")

        except Exception as error:
            print(f"Ошибка scheduler: {error}")

        await asyncio.sleep(30)
