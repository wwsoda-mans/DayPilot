from datetime import datetime, timedelta
from database import get_schedule_for_day, get_tasks


def to_minutes(value):
    hour, minute = map(int, value.split(":"))
    return hour * 60 + minute


def to_time(value):
    return f"{value // 60:02d}:{value % 60:02d}"


def make_day_plan(user_id, target_date):
    """
    Простое планирование задач на выбранный день.
    Занятость из недельного расписания блокирует соответствующие интервалы.
    Невыполненные задачи распределяются по свободным окнам с 08:00 до 22:00.
    """
    weekday = target_date.weekday()
    busy = get_schedule_for_day(user_id, weekday)

    intervals = []
    for block in busy:
        intervals.append((to_minutes(block["start_time"]), to_minutes(block["end_time"]), block["activity"]))

    intervals.sort()

    tasks = get_tasks(user_id, include_completed=False)
    tasks = sorted(tasks, key=lambda task: (-task["priority"], task["id"]))

    cursor = 8 * 60
    end_of_day = 22 * 60
    plan = []

    for start, end, activity in intervals:
        if cursor < start:
            plan.append({
                "start": cursor,
                "end": start,
                "title": None
            })
        plan.append({
            "start": start,
            "end": end,
            "title": activity
        })
        cursor = max(cursor, end)

    if cursor < end_of_day:
        plan.append({"start": cursor, "end": end_of_day, "title": None})

    result = []
    for task in tasks:
        duration = max(15, int(task["duration"] or 60))
        placed = False

        for slot in plan:
            if slot["title"] is not None:
                continue
            available = slot["end"] - slot["start"]
            if available >= duration:
                start = slot["start"]
                finish = start + duration
                result.append({
                    "start": to_time(start),
                    "end": to_time(finish),
                    "title": task["title"],
                    "task_id": task["id"]
                })
                slot["start"] = finish
                placed = True
                break

        if not placed:
            result.append({
                "start": None,
                "end": None,
                "title": task["title"],
                "task_id": task["id"],
                "unscheduled": True
            })

    for slot in plan:
        if slot["title"] is not None:
            result.append({
                "start": to_time(slot["start"]),
                "end": to_time(slot["end"]),
                "title": slot["title"],
                "busy": True
            })

    result.sort(key=lambda item: item.get("start") or "99:99")
    return result
