"""Desktop automation — typing, screenshots, media keys, lock screen, folders."""
# Автоматизация рабочего стола
import ctypes
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

import keyboard
from PIL import ImageGrab

# --- Windows virtual-key codes for media keys ---
_VK_MEDIA_PLAY_PAUSE = 0xB3
_VK_MEDIA_NEXT_TRACK = 0xB0
_VK_MEDIA_PREV_TRACK = 0xB1
_KEYEVENTF_KEYUP = 0x0002


def _press_key(vk: int) -> None:
    # Одиночное нажатие + отпускание виртуальной клавиши
    ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
    ctypes.windll.user32.keybd_event(vk, 0, _KEYEVENTF_KEYUP, 0)


# --- Skill: type text into the currently focused window ---

def type_text(text: str, lang: str = "en") -> str:
    """Type `text` into whatever window is currently focused."""
    # Даём пользователю пару миллисекунд не тыкать никуда после команды
    time.sleep(0.3)
    keyboard.write(text, delay=0.01)
    if lang == "ru":
        return f"Напечатано: {text}"
    return f"Typed: {text}"


# --- Skill: take a screenshot and save to Desktop ---

def take_screenshot(lang: str = "en") -> str:
    """Grab the full screen and save a timestamped PNG to the Desktop."""
    desktop = Path.home() / "Desktop"
    desktop.mkdir(exist_ok=True)
    name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    ImageGrab.grab().save(desktop / name)
    if lang == "ru":
        return f"Скриншот сохранён на рабочий стол: {name}"
    return f"Screenshot saved to Desktop as {name}"


# --- Skill: play / pause the currently active media source ---

def play_pause_media(lang: str = "en") -> str:
    """Send the Windows Play/Pause media key. Works with Spotify, YouTube, etc."""
    _press_key(_VK_MEDIA_PLAY_PAUSE)
    return "Воспроизведение переключено" if lang == "ru" else "Media toggled"


def next_track(lang: str = "en") -> str:
    _press_key(_VK_MEDIA_NEXT_TRACK)
    return "Следующий трек" if lang == "ru" else "Next track"


def previous_track(lang: str = "en") -> str:
    _press_key(_VK_MEDIA_PREV_TRACK)
    return "Предыдущий трек" if lang == "ru" else "Previous track"


# --- Skill: lock the Windows workstation ---

def lock_screen(lang: str = "en") -> str:
    """Lock the current Windows session."""
    ctypes.windll.user32.LockWorkStation()
    return "Компьютер заблокирован" if lang == "ru" else "Locking the computer"


# --- Skill: open a well-known folder ---

_FOLDER_MAP = {
    "downloads":  Path.home() / "Downloads",
    "documents":  Path.home() / "Documents",
    "desktop":    Path.home() / "Desktop",
    "pictures":   Path.home() / "Pictures",
    "music":      Path.home() / "Music",
    "videos":     Path.home() / "Videos",
    # Russian aliases the LLM may pass through
    "загрузки":   Path.home() / "Downloads",
    "документы":  Path.home() / "Documents",
    "рабочий стол": Path.home() / "Desktop",
    "изображения": Path.home() / "Pictures",
    "музыка":     Path.home() / "Music",
    "видео":      Path.home() / "Videos",
}


def open_folder(folder_name: str, lang: str = "en") -> str:
    """Open one of the standard user folders in Windows Explorer."""
    key = folder_name.lower().strip()
    path = _FOLDER_MAP.get(key)
    if path is None:
        if lang == "ru":
            return f"Не знаю такой папки: {folder_name}"
        return f"Unknown folder: {folder_name}"
    subprocess.Popen(["explorer.exe", str(path)])
    if lang == "ru":
        return f"Открываю {folder_name}"
    return f"Opening {folder_name}"
