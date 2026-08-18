"""Launch desktop applications on Windows — allowlisted, no shell=True."""
# Запуск и закрытие приложений
import glob
import os
import subprocess

# Псевдонимы для удобных команд голосом. VALUES here define the allowlist —
# unknown app names from the LLM are rejected in open_application().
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
    # Russian aliases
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

# Union of everything we're willing to launch.
ALLOWED = set(ALIASES.values()) | set(EXPLICIT_PATHS.keys())


def _resolve_and_launch(target: str) -> bool:
    """Try explicit installed paths first, fall back to Windows Shell via
    os.startfile (which uses ShellExecute — no shell interpretation of the
    target string, unlike subprocess with shell=True)."""
    # 1) Explicit installed paths
    for path in EXPLICIT_PATHS.get(target, []):
        matches = glob.glob(path) if "*" in path else [path]
        for m in matches:
            if os.path.exists(m):
                if m.endswith("Update.exe"):  # Discord's launcher quirk
                    subprocess.Popen([m, "--processStart", "Discord.exe"], shell=False)
                else:
                    os.startfile(m)
                return True
    # 2) Fall through to Windows App Paths / PATH via os.startfile
    try:
        os.startfile(target)
        return True
    except OSError:
        return False


def open_application(app_name: str, lang: str = "en") -> str:
    """Open a desktop app by common name. Allowlist-enforced — unknown
    names are rejected instead of silently invoking the shell."""
    key = app_name.lower().strip()
    target = ALIASES.get(key, key)
    if target not in ALLOWED:
        if lang == "ru":
            return f"Приложение '{app_name}' не в списке разрешённых. Добавь его в ALIASES."
        return f"App '{app_name}' is not in the allowlist. Add it to ALIASES or EXPLICIT_PATHS."
    launched = _resolve_and_launch(target)
    if not launched:
        if lang == "ru":
            return f"Не удалось запустить {app_name} — приложение не найдено."
        return f"Failed to launch {app_name} — not found."
    if lang == "ru":
        return f"Открываю {app_name}"
    return f"Opening {app_name}"


def close_application(app_name: str, lang: str = "en") -> str:
    """Force-close all processes matching a given executable name. Allowlisted."""
    key = app_name.lower().strip()
    exe = ALIASES.get(key, key)
    if exe not in ALLOWED:
        if lang == "ru":
            return f"Приложение '{app_name}' не в списке разрешённых."
        return f"App '{app_name}' is not in the allowlist."
    if not exe.endswith(".exe"):
        exe += ".exe"
    # Fixed argv, shell=False — no injection surface
    subprocess.run(["taskkill", "/F", "/IM", exe],
                   capture_output=True, text=True, shell=False)
    if lang == "ru":
        return f"{app_name} закрыт"
    return f"Closed {app_name}"
