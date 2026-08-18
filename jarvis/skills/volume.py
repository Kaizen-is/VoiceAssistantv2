"""Windows master volume control via pycaw."""
# Управление громкостью через pycaw
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


def _get_endpoint():
    # Получаем COM-интерфейс главного вывода
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return cast(interface, POINTER(IAudioEndpointVolume))


def set_volume(percent: int, lang: str = "en") -> str:
    """Set system volume to percent (0–100)."""
    # Обрезаем в диапазон 0-100
    percent = max(0, min(100, int(percent)))
    _get_endpoint().SetMasterVolumeLevelScalar(percent / 100.0, None)
    if lang == "ru":
        return f"Громкость установлена на {percent} процентов"
    return f"Volume set to {percent} percent"


def get_volume(lang: str = "en") -> str:
    # Текущая громкость в процентах
    level = _get_endpoint().GetMasterVolumeLevelScalar()
    pct = int(level * 100)
    if lang == "ru":
        return f"Громкость на уровне {pct} процентов"
    return f"Volume is at {pct} percent"


def mute(lang: str = "en") -> str:
    _get_endpoint().SetMute(1, None)
    return "Звук выключен" if lang == "ru" else "Muted"


def unmute(lang: str = "en") -> str:
    _get_endpoint().SetMute(0, None)
    return "Звук включён" if lang == "ru" else "Unmuted"
