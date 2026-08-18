"""System info skills — time, date, hardware stats."""
# Системная информация: время, дата, железо
from datetime import datetime
import psutil

# Локализация дней недели и месяцев (strftime использует системную локаль,
# на Windows её не переключишь надёжно — держим таблицы явно)
RU_WEEKDAYS = {
    0: "понедельник", 1: "вторник", 2: "среда", 3: "четверг",
    4: "пятница", 5: "суббота", 6: "воскресенье",
}
RU_MONTHS = {
    1: "января", 2: "февраля", 3: "марта", 4: "апреля",
    5: "мая", 6: "июня", 7: "июля", 8: "августа",
    9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
}


def get_time(lang: str = "en") -> str:
    # Текущее время в формате ЧЧ:ММ
    now = datetime.now()
    hhmm = now.strftime('%H:%M')
    if lang == "ru":
        return f"Сейчас {hhmm}"
    return f"It is {hhmm}"


def get_date(lang: str = "en") -> str:
    # Дата и день недели
    now = datetime.now()
    if lang == "ru":
        return f"Сегодня {RU_WEEKDAYS[now.weekday()]}, {now.day} {RU_MONTHS[now.month]} {now.year}"
    return f"Today is {now.strftime('%A, %B %d, %Y')}"


def get_system_stats(lang: str = "en") -> str:
    # Загрузка процессора и памяти
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    if lang == "ru":
        return f"Процессор {cpu:.0f} процентов, память {mem:.0f} процентов"
    return f"CPU {cpu:.0f} percent, memory {mem:.0f} percent"


def get_battery(lang: str = "en") -> str:
    # Уровень заряда батареи
    battery = psutil.sensors_battery()
    if battery is None:
        if lang == "ru":
            return "Батарея не обнаружена — вероятно, это настольный ПК."
        return "No battery detected — this is likely a desktop."
    pct = int(battery.percent)
    if lang == "ru":
        state = "заряжается" if battery.power_plugged else "от аккумулятора"
        return f"Батарея {pct} процентов, {state}"
    state = "charging" if battery.power_plugged else "on battery"
    return f"Battery at {pct} percent, {state}"
