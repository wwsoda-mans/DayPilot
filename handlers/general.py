
from datetime import date

from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

from database import get_tasks, get_schedule
from handlers.tasks import TaskForm
from handlers.schedule import ScheduleForm
from services.planner import make_day_plan
from services.schedule_parser import weekday_name

router = Router()


def main_keyboard():
    builder = ReplyKeyboardBuilder()

    builder.button(text="📅 Мой день")
    builder.button(text="📝 Мои задачи")
    builder.button(text="➕ Добавить задачу")
    builder.button(text="🗓 Моё расписание")
    builder.button(text="🧠 Составить план")
    builder.button(text="📊 Статистика")

    builder.adjust(2, 2, 2)

    return builder.as_markup(resize_keyboard=True)


@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()

    await message.answer(
        "Привет! Я DayPilot — твой личный помощник.\n\n"
        "Я помогу тебе организовать день и выполнять задачи.\n\n"
        "Выбери нужное действие в меню ниже.",
        reply_markup=main_keyboard()
    )


@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "📌 Возможности DayPilot:\n\n"
        "➕ Добавить задачу\n"
        "📝 Посмотреть задачи\n"
        "🗓 Посмотреть расписание\n"
        "🧠 Составить план\n"
        "📊 Посмотреть статистику\n\n"
        "Также доступны команды /add, /tasks, /schedule, /plan и /stats."
    )


@router.message(lambda m: m.text == "➕ Добавить задачу")
async def add_button(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(TaskForm.title)

    await message.answer("Какую задачу нужно добавить?")


@router.message(lambda m: m.text == "📝 Мои задачи")
async def tasks_button(message: Message):
    tasks = get_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач. Нажми «Добавить задачу».")
        return

    for task in tasks:
        status = "✅ Выполнена" if task["completed"] else "⏳ Не выполнена"
        deadline = task["deadline"] or "Без срока"

        builder = InlineKeyboardBuilder()

        if not task["completed"]:
            builder.button(
                text="✅ Выполнено",
                callback_data=f"done:{task['id']}"
            )

        builder.button(
            text="🗑 Удалить",
            callback_data=f"delete:{task['id']}"
        )

        builder.adjust(2)

        await message.answer(
            f"Задача #{task['id']}\n\n"
            f"{task['title']}\n"
            f"Срок: {deadline}\n"
            f"Продолжительность: {task['duration']} мин.\n"
            f"Статус: {status}",
            reply_markup=builder.as_markup()
        )


@router.message(lambda m: m.text == "🗓 Моё расписание")
async def schedule_button(message: Message):
    blocks = get_schedule(message.from_user.id)

    if not blocks:
        await message.answer(
            "Расписание ещё не настроено.\n\n"
            "Напиши /schedule, чтобы добавить его."
        )
        return

    lines = ["🗓 Твоё расписание:\n"]

    for block in blocks:
        lines.append(
            f"{weekday_name(block['weekday'])}: "
            f"{block['start_time']}–{block['end_time']} "
            f"({block['activity']})"
        )

    lines.append("\nЧтобы изменить расписание, отправь /schedule.")

    await message.answer("\n".join(lines))


@router.message(lambda m: m.text == "🧠 Составить план")
async def plan_button(message: Message):
    items = make_day_plan(message.from_user.id, date.today())

    if not items:
        await message.answer(
            "Пока нечего планировать.\n\n"
            "Сначала добавь задачи и настрой расписание."
        )
        return

    lines = ["🧠 Твой план на сегодня:\n"]

    for item in items:
        if item.get("unscheduled"):
            lines.append(f"⚠️ Не удалось разместить: {item['title']}")
        else:
            title = "Занято: " + item["title"] if item.get("busy") else item["title"]
            lines.append(
                f"{item['start']}–{item['end']} — {title}"
            )

    await message.answer("\n".join(lines))


@router.message(lambda m: m.text == "📅 Мой день")
async def today_button(message: Message):
    items = make_day_plan(message.from_user.id, date.today())

    if not items:
        await message.answer("На сегодня пока нет запланированных дел.")
        return

    lines = ["📅 Твой день:\n"]

    for item in items:
        if item.get("unscheduled"):
            lines.append(f"⚠️ Не запланировано: {item['title']}")
        else:
            title = "Занято: " + item["title"] if item.get("busy") else item["title"]
            lines.append(f"{item['start']}–{item['end']} — {title}")

    await message.answer("\n".join(lines))


@router.message(lambda m: m.text == "📊 Статистика")
async def stats_button(message: Message):
    tasks = get_tasks(message.from_user.id)

    total = len(tasks)
    completed = sum(1 for task in tasks if task["completed"])
    pending = total - completed

    percent = round(completed / total * 100) if total else 0

    await message.answer(
        "📊 Твоя статистика\n\n"
        f"Всего задач: {total}\n"
        f"Выполнено: {completed}\n"
        f"Осталось: {pending}\n"
        f"Прогресс: {percent}%"
    )


@router.message(Command("stats"))
async def stats_command(message: Message):
    await stats_button(message)
