from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import replace_schedule, get_schedule
from services.schedule_parser import parse_schedule, weekday_name

router = Router()


class ScheduleForm(StatesGroup):
    waiting_text = State()
    waiting_confirm = State()


@router.message(Command("schedule"))
async def schedule_start(message: Message, state: FSMContext):
    await state.set_state(ScheduleForm.waiting_text)
    await message.answer(
        "Напиши своё недельное расписание обычным текстом.\n\n"
        "Например:\n"
        "В понедельник пары с 14:00 до 20:00.\n"
        "Во вторник работаю с 09:00 до 17:00.\n"
        "В среду выходной.\n"
        "В четверг учусь с 10:00 до 16:00.\n\n"
        "Пока лучше указывать время цифрами. "
        "Можно написать несколько интервалов на один день."
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Действие отменено.")


@router.message(ScheduleForm.waiting_text)
async def receive_schedule(message: Message, state: FSMContext):
    try:
        blocks = parse_schedule(message.text or "")
    except ValueError as error:
        await message.answer(f"Не получилось распознать расписание:\n{error}\n\nПопробуй ещё раз или отправь /cancel.")
        return

    await state.update_data(blocks=blocks)
    lines = ["Проверь, правильно ли я понял расписание:\n"]
    for block in blocks:
        lines.append(
            f"{weekday_name(block['weekday'])}: "
            f"{block['start']}–{block['end']} ({block['activity']})"
        )

    if not blocks:
        lines.append("Все дни указаны как свободные.")

    lines.append("\nОтправь «да», чтобы сохранить, или «нет», чтобы отменить.")
    await message.answer("\n".join(lines))
    await state.set_state(ScheduleForm.waiting_confirm)


@router.message(lambda message: message.text and message.text.lower().strip() in ("да", "подтверждаю", "сохранить"))
async def confirm_schedule(message: Message, state: FSMContext):
    current = await state.get_state()
    if current != ScheduleForm.waiting_confirm.state:
        return

    data = await state.get_data()
    blocks = data.get("blocks", [])
    replace_schedule(message.from_user.id, blocks)
    await state.clear()
    await message.answer("Расписание сохранено! Теперь можешь использовать /plan.")


@router.message(lambda message: message.text and message.text.lower().strip() in ("нет", "отмена"))
async def reject_schedule(message: Message, state: FSMContext):
    current = await state.get_state()
    if current == ScheduleForm.waiting_confirm.state:
        await state.clear()
        await message.answer("Новое расписание не сохранено. Отправь /schedule, чтобы попробовать снова.")


@router.message(Command("myschedule"))
async def show_schedule(message: Message):
    blocks = get_schedule(message.from_user.id)
    if not blocks:
        await message.answer("Расписание пока не задано. Используй /schedule.")
        return

    lines = ["Твоё расписание:\n"]
    for block in blocks:
        lines.append(
            f"{weekday_name(block['weekday'])}: "
            f"{block['start_time']}–{block['end_time']} ({block['activity']})"
        )
    await message.answer("\n".join(lines))
