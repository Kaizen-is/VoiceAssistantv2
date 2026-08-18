"""Launch desktop applications on Windows."""
# Запуск и закрытие приложений
import glob
import os
import subprocess

# Псевдонимы для удобных команд голосом
ALIASES = {
    "chrome": "chrome",
    "firefox": "firefox",
    "edge": "msedge",
    "notepad": "notepad",
    "calculator": "calc",
    "calc": "calc",
    "explorer": "explorer",
    "spotify": "spotify",
    "vscode": "code",
    "vs code": "code",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "telegram": "telegram",
    "discord": "discord",
    "steam": "steam",
    "стим": "steam",
    "телеграм": "telegram",
    "телеграмм": "telegram",
    "дискорд": "discord",
    "блокнот": "notepad",
    "калькулятор": "calc",
    "проводник": "explorer",
    "хром": "chrome",
    "ворд": "winword",
    "эксель": "excel",
}

# Some apps (Steam, Telegram Desktop) may not register in Windows App Paths.
# Try these explicit locations first — first hit wins.
EXPLICIT_PATHS = {
    "steam": [
        r"C:\Program Files (x86)\Steam\Steam.exe",
        r"C:\Program Files\Steam\Steam.exe",
    ],
    "telegram": [
        os.path.expandvars(r"%LocalAppData%\Programs\Telegram Desktop\Telegram.exe"),
        os.path.expandvars(r"%AppData%\Telegram Desktop\Telegram.exe"),
        r"C:\Program Files\Telegram Desktop\Telegram.exe",
        r"C:\Program Files (x86)\Telegram Desktop\Telegram.exe",
    ],
    "discord": [
        os.path.expandvars(r"%LocalAppData%\Discord\Update.exe"),
    ],
}


def _resolve_and_launch(target: str) -> bool:
    """Try explicit paths first, then fall back to Windows `start`."""
    for path in EXPLICIT_PATHS.get(target, []):
        # Some entries may use wildcards for versioned folders
        matches = glob.glob(path) if "*" in path else [path]
        for m in matches:
            if os.path.exists(m):
                if m.endswith("Update.exe"):  # Discord's launcher quirk
                    subprocess.Popen([m, "--processStart", "Discord.exe"])
                else:
                    subprocess.Popen([m])
                return True
    # Fall back to App Paths / PATH lookup
    subprocess.Popen(f'start "" {target}', shell=True)
    return False


def open_application(app_name: str, lang: str = "en") -> str:
    """Open a desktop app by common name. Tries known install paths first,
    then Windows App Paths so registered apps (Chrome, Spotify, ...) resolve
    without hardcoded exes."""
    target = ALIASES.get(app_name.lower().strip(), app_name.lower().strip())
    _resolve_and_launch(target)
    if lang == "ru":
        return f"Открываю {app_name}"
    return f"Opening {app_name}"


def close_application(app_name: str, lang: str = "en") -> str:
    """Force-close all processes matching a given executable name."""
    # Убиваем процесс через taskkill
    exe = ALIASES.get(app_name.lower().strip(), app_name)
    if not exe.endswith(".exe"):
        exe += ".exe"
    subprocess.run(["taskkill", "/F", "/IM", exe],
                   capture_output=True, text=True)
    if lang == "ru":
        return f"{app_name} закрыт"
    return f"Closed {app_name}"
