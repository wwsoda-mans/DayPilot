import re

DAY_NAMES = {
    "понедельник": 0, "понедельника": 0,
    "вторник": 1, "вторника": 1,
    "среда": 2, "среду": 2, "среды": 2,
    "четверг": 3, "четверга": 3,
    "пятница": 4, "пятницу": 4, "пятницы": 4,
    "суббота": 5, "субботу": 5, "субботы": 5,
    "воскресенье": 6, "воскресенье": 6,
}
DAY_PATTERN = re.compile(
    r"\b(понедельник(?:а)?|вторник(?:а)?|сред[ауы]|четверг(?:а)?|пятниц[ауы]|суббот[ауы]|воскресенье)\b",
    re.IGNORECASE
)

TIME_RANGE_PATTERNS = [
    re.compile(r"(?<!\d)(\d{1,2})(?::(\d{2}))?\s*(?:-|–|—|до)\s*(\d{1,2})(?::(\d{2}))?(?!\d)", re.I),
    re.compile(r"\bс\s+(\d{1,2})(?::(\d{2}))?\s+до\s+(\d{1,2})(?::(\d{2}))?\b", re.I),
]


def parse_time_ranges(text):
    found = []
    for pattern in TIME_RANGE_PATTERNS:
        for match in pattern.finditer(text):
            groups = match.groups()
            start_h = int(groups[0])
            start_m = int(groups[1] or 0)
            end_h = int(groups[2])
            end_m = int(groups[3] or 0)

            if not (0 <= start_h <= 23 and 0 <= end_h <= 24):
                continue
            if not (0 <= start_m <= 59 and 0 <= end_m <= 59):
                continue
            if end_h == 24 and end_m != 0:
                continue

            start = start_h * 60 + start_m
            end = end_h * 60 + end_m
            if end > start:
                item = (start, end)
                if item not in found:
                    found.append(item)
    return sorted(found)


def format_time(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def parse_schedule(text):
    """
    Возвращает список блоков:
    [{"weekday": 0, "start": "14:00", "end": "20:00", "activity": "Занято"}]
    Поддерживает цифровое время: «в понедельник пары с 14 до 20».
    """
    matches = list(DAY_PATTERN.finditer(text.lower()))
    if not matches:
        raise ValueError(
            "Не нашёл дни недели. Напиши, например: "
            "«В понедельник пары с 14:00 до 20:00»."
        )

    blocks = []
    for index, match in enumerate(matches):
        day_word = match.group(1).lower()
        weekday = DAY_NAMES[day_word]
        start_pos = match.end()
        end_pos = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        day_text = text[start_pos:end_pos].strip(" ,.;\n")
        lower_text = day_text.lower()

        if any(word in lower_text for word in ("выходной", "отдыхаю", "свободен", "свободна")):
            continue

        ranges = parse_time_ranges(day_text)
        if not ranges:
            raise ValueError(
                f"Для дня «{day_word}» не удалось найти время. "
                "Укажи его в формате «с 14:00 до 20:00»."
            )

        activity = "Занято"
        if "пары" in lower_text or "учусь" in lower_text or "учёба" in lower_text or "учеба" in lower_text:
            activity = "Учёба"
        elif "работ" in lower_text or "смен" in lower_text:
            activity = "Работа"

        for start, end in ranges:
            blocks.append({
                "weekday": weekday,
                "start": format_time(start),
                "end": format_time(end),
                "activity": activity
            })

    # Проверка пересечений в рамках одного дня.
    for weekday in range(7):
        day_blocks = sorted(
            [b for b in blocks if b["weekday"] == weekday],
            key=lambda b: b["start"]
        )
        for i in range(1, len(day_blocks)):
            if day_blocks[i]["start"] < day_blocks[i - 1]["end"]:
                raise ValueError("В расписании есть пересекающиеся интервалы. Проверь время.")

    return blocks


def weekday_name(weekday):
    return [
        "Понедельник", "Вторник", "Среда", "Четверг",
        "Пятница", "Суббота", "Воскресенье"
    ][weekday]
