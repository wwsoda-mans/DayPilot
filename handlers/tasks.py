from datetime import datetime
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import add_task, get_tasks, complete_task, delete_task

router = Router()


class TaskForm(StatesGroup):
    title = State()
    deadline = State()
    duration = State()


@router.message(Command("add"))
async def add_command(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(TaskForm.title)
    await message.answer("Какую задачу нужно добавить?")


@router.message(TaskForm.title)
async def get_title(message: Message, state: FSMContext):
    title = (message.text or "").strip()
    if not title or title.startswith("/"):
        await message.answer("Напиши название задачи обычным текстом.")
        return

    await state.update_data(title=title)
    await state.set_state(TaskForm.deadline)
    await message.answer(
        "Укажи дедлайн в формате ГГГГ-ММ-ДД ЧЧ:ММ.\n"
        "Например: 2026-12-08 15:00\n"
        "Или напиши «без срока»."
    )


@router.message(TaskForm.deadline)
async def get_deadline(message: Message, state: FSMContext):
    value = (message.text or "").strip()
    if value.lower() in ("без срока", "нет", "не знаю"):
        deadline = None
    else:
        try:
            datetime.strptime(value, "%Y-%m-%d %H:%M")
            deadline = value
        except ValueError:
            await message.answer("Неверный формат. Используй ГГГГ-ММ-ДД ЧЧ:ММ или напиши «без срока».")
            return

    await state.update_data(deadline=deadline)
    await state.set_state(TaskForm.duration)
    await message.answer("Сколько минут займёт задача? Напиши число, например 60.")


@router.message(TaskForm.duration)
async def get_duration(message: Message, state: FSMContext):
    try:
        duration = int((message.text or "").strip())
        if duration < 5 or duration > 720:
            raise ValueError
    except ValueError:
        await message.answer("Укажи число от 5 до 720 минут.")
        return

    data = await state.get_data()
    add_task(
        message.from_user.id,
        data["title"],
        data["deadline"],
        duration
    )
    await state.clear()
    await message.answer("Задача сохранена! Посмотреть список можно командой /tasks.")


@router.message(Command("tasks"))
async def show_tasks(message: Message):
    tasks = get_tasks(message.from_user.id)
    if not tasks:
        await message.answer("У тебя пока нет задач. Используй /add.")
        return

    for task in tasks:
        status = "✅ Выполнена" if task["completed"] else "⏳ Не выполнена"
        deadline = task["deadline"] or "Без срока"
        builder = InlineKeyboardBuilder()

        if not task["completed"]:
            builder.button(text="✅ Выполнено", callback_data=f"done:{task['id']}")
        builder.button(text="🗑 Удалить", callback_data=f"delete:{task['id']}")
        builder.adjust(2)

        await message.answer(
            f"Задача #{task['id']}\n"
            f"{task['title']}\n\n"
            f"Дедлайн: {deadline}\n"
            f"Длительность: {task['duration']} мин.\n"
            f"Приоритет: {task['priority']}/3\n"
            f"Статус: {status}",
            reply_markup=builder.as_markup()
        )


@router.callback_query(lambda c: c.data and c.data.startswith("done:"))
async def mark_done(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    result = complete_task(task_id, callback.from_user.id)
    if result:
        await callback.answer("Задача выполнена!")
        await callback.message.edit_reply_markup(reply_markup=None)
    else:
        await callback.answer("Задача не найдена.", show_alert=True)


@router.callback_query(lambda c: c.data and c.data.startswith("delete:"))
async def remove_task(callback: CallbackQuery):
    task_id = int(callback.data.split(":")[1])
    result = delete_task(task_id, callback.from_user.id)
    if result:
        await callback.message.delete()
        await callback.answer("Задача удалена!")
    else:
        await callback.answer("Задача не найдена.", show_alert=True)


@router.message(Command("stats"))
async def stats(message: Message):
    tasks = get_tasks(message.from_user.id)
    total = len(tasks)
    completed = sum(1 for task in tasks if task["completed"])
    pending = total - completed
    percent = round(completed / total * 100) if total else 0

    await message.answer(
        f"📊 Твоя статистика\n\n"
        f"Всего задач: {total}\n"
        f"Выполнено: {completed}\n"
        f"Осталось: {pending}\n"
        f"Прогресс: {percent}%"
    )
