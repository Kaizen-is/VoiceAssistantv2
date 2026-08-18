"""Skill registry + JSON schemas the LLM sees + dispatch helper.

Adding a new skill = write a Python function in jarvis/skills/,
then add one entry to SKILLS and one to TOOL_SCHEMAS below. That's it.
"""
# Реестр скиллов и их схемы для LLM
from jarvis.skills import apps, web, system, volume, desktop, gaming, messaging

# --- Таблица диспетчера: имя → функция ---
SKILLS = {
    "open_application":   apps.open_application,
    "close_application":  apps.close_application,
    "youtube_search":     web.youtube_search,
    "google_search":      web.google_search,
    "open_url":           web.open_url,
    "get_time":           system.get_time,
    "get_date":           system.get_date,
    "get_system_stats":   system.get_system_stats,
    "get_battery":        system.get_battery,
    "set_volume":         volume.set_volume,
    "get_volume":         volume.get_volume,
    "mute":               volume.mute,
    "unmute":             volume.unmute,
    "type_text":          desktop.type_text,
    "take_screenshot":    desktop.take_screenshot,
    "play_pause_media":   desktop.play_pause_media,
    "next_track":         desktop.next_track,
    "previous_track":     desktop.previous_track,
    "lock_screen":        desktop.lock_screen,
    "open_folder":        desktop.open_folder,
    "launch_game":        gaming.launch_game,
    "open_steam":         gaming.open_steam,
    "send_telegram":      messaging.send_telegram,
    "open_telegram_chat": messaging.open_telegram_chat,
}

# --- Схемы для LLM (JSON-schema стиль) ---
TOOL_SCHEMAS = [
    {
        "name": "open_application",
        "description": "Launch a desktop application by common name (Chrome, Notepad, Spotify, Word, VS Code, etc.).",
        "parameters": {
            "type": "object",
            "properties": {"app_name": {"type": "string", "description": "Common name of the app to open."}},
            "required": ["app_name"],
        },
    },
    {
        "name": "close_application",
        "description": "Force-close a running desktop application by name.",
        "parameters": {
            "type": "object",
            "properties": {"app_name": {"type": "string"}},
            "required": ["app_name"],
        },
    },
    {
        "name": "youtube_search",
        "description": "Open YouTube in the browser and search for a query. Use for any request to find, watch, or play videos.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search terms in English."}},
            "required": ["query"],
        },
    },
    {
        "name": "google_search",
        "description": "Open Google search results for a query in the default browser.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
    {
        "name": "open_url",
        "description": "Open a specific URL in the default browser.",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Full URL, with or without protocol."}},
            "required": ["url"],
        },
    },
    {
        "name": "get_time",
        "description": "Tell the user the current time.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_date",
        "description": "Tell the user today's date and day of the week.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_system_stats",
        "description": "Report current CPU and memory usage.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_battery",
        "description": "Report battery level and charging state.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "set_volume",
        "description": "Set system master volume to a percentage between 0 and 100.",
        "parameters": {
            "type": "object",
            "properties": {"percent": {"type": "integer", "description": "0 to 100"}},
            "required": ["percent"],
        },
    },
    {
        "name": "get_volume",
        "description": "Report the current system volume level.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "mute",
        "description": "Mute the system master volume.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "unmute",
        "description": "Unmute the system master volume.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "type_text",
        "description": "Type the given text into whatever window is currently focused (e.g., after opening Notepad, use this to write in it).",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Exact text to type."}},
            "required": ["text"],
        },
    },
    {
        "name": "take_screenshot",
        "description": "Capture the full screen and save a PNG to the Desktop with a timestamp.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "play_pause_media",
        "description": "Toggle play/pause on the currently active media player (Spotify, YouTube, etc.).",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "next_track",
        "description": "Skip to the next media track.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "previous_track",
        "description": "Go back to the previous media track.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "lock_screen",
        "description": "Lock the Windows workstation (returns to sign-in screen).",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "open_folder",
        "description": "Open a standard user folder in Windows Explorer. Accepts: downloads, documents, desktop, pictures, music, videos.",
        "parameters": {
            "type": "object",
            "properties": {"folder_name": {"type": "string", "description": "One of: downloads, documents, desktop, pictures, music, videos."}},
            "required": ["folder_name"],
        },
    },
    {
        "name": "launch_game",
        "description": "Launch a Steam game by common name (e.g. 'CS2', 'Dota 2', 'GTA V', 'Cyberpunk', 'Elden Ring'). Steam must be installed and signed in.",
        "parameters": {
            "type": "object",
            "properties": {"game_name": {"type": "string", "description": "Common name of the game."}},
            "required": ["game_name"],
        },
    },
    {
        "name": "open_steam",
        "description": "Open the Steam client itself (main window), without launching any specific game.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "send_telegram",
        "description": "Send a Telegram message to a specific @username. Requires Telegram Desktop installed and signed in. Opens the chat, pre-fills the text, and presses Enter to send.",
        "parameters": {
            "type": "object",
            "properties": {
                "recipient": {"type": "string", "description": "Telegram @username (leading @ optional)."},
                "message": {"type": "string", "description": "Exact message text to send."},
            },
            "required": ["recipient", "message"],
        },
    },
    {
        "name": "open_telegram_chat",
        "description": "Open a Telegram chat with a specific @username WITHOUT sending anything (for browsing or manually typing).",
        "parameters": {
            "type": "object",
            "properties": {"recipient": {"type": "string", "description": "Telegram @username."}},
            "required": ["recipient"],
        },
    },
]


# Skills with side effects the user should be visibly aware of. When the
# dispatcher runs one of these, it prints "[!!] risky action: ..." to the
# console so there is a traceable record in the demo log. Not a hard block —
# a user who wants to disable a skill entirely deletes its entry from SKILLS.
RISKY_SKILLS = {
    "lock_screen",          # locks the workstation
    "close_application",    # force-kills a process (unsaved work lost)
    "send_telegram",        # sends a message on the user's behalf
    "type_text",            # keyboard emulation into focused window
    "set_volume",           # changes system audio
    "mute",
    "unmute",
    "take_screenshot",      # writes a PNG to Desktop
    "launch_game",          # starts a Steam game
    "open_steam",
}


def dispatch(tool_name: str, tool_args: dict, lang: str = "en") -> str:
    """Look up the skill, call it, return the string response for TTS."""
    # Ищем функцию и вызываем с аргументами + языком пользователя
    func = SKILLS.get(tool_name)
    if func is None:
        return f"Unknown skill: {tool_name}"
    if tool_name in RISKY_SKILLS:
        # Видимое предупреждение перед действием с побочным эффектом
        print(f"[!!] risky action: {tool_name}({tool_args or {}})")
    try:
        return func(lang=lang, **(tool_args or {}))
    except Exception as e:
        # Ошибку возвращаем как строку — озвучится
        return f"Skill {tool_name} failed: {e}"
