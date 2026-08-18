"""Launch Steam games by name via the steam:// URL protocol."""
# Запуск игр через Steam URL
import subprocess

# Популярные игры → Steam App ID (полный список: steamdb.info)
STEAM_GAMES = {
    "counter strike":       730,   # CS2
    "counter-strike":       730,
    "cs2":                  730,
    "cs 2":                 730,
    "csgo":                 730,   # legacy id also loads CS2
    "cs go":                730,
    "dota 2":               570,
    "dota":                 570,
    "team fortress 2":      440,
    "tf2":                  440,
    "gta v":                271590,
    "gta 5":                271590,
    "grand theft auto v":   271590,
    "witcher 3":            292030,
    "the witcher 3":        292030,
    "cyberpunk 2077":       1091500,
    "cyberpunk":            1091500,
    "elden ring":           1245620,
    "rust":                 252490,
    "pubg":                 578080,
    "rocket league":        252950,
    "terraria":             105600,
    "portal 2":             620,
    "portal":               400,
    "half life 2":          220,
    "half-life 2":          220,
    "left 4 dead 2":        550,
    "l4d2":                 550,
    "civilization 6":       289070,
    "civ 6":                289070,
    "stardew valley":       413150,
    "hollow knight":        367520,
    "hades":                1145360,
    "warframe":             230410,
    "apex legends":         1172470,
    # Russian aliases the LLM might pass through
    "контр страйк":         730,
    "контер страйк":        730,
    "дота":                 570,
    "дота 2":               570,
}


def launch_game(game_name: str, lang: str = "en") -> str:
    """Launch a Steam game by common name. Steam must be installed and signed in."""
    key = game_name.lower().strip()
    appid = STEAM_GAMES.get(key)
    if appid is None:
        if lang == "ru":
            return f"Не знаю такую игру: {game_name}. Добавь её в STEAM_GAMES."
        return f"I don't know that game: {game_name}. Add it to STEAM_GAMES."
    # steam://rungameid/<appid> triggers Steam to launch the game
    subprocess.Popen(f'start steam://rungameid/{appid}', shell=True)
    if lang == "ru":
        return f"Запускаю {game_name}"
    return f"Launching {game_name}"


def open_steam(lang: str = "en") -> str:
    """Just open the Steam client (no game)."""
    subprocess.Popen('start steam://open/main', shell=True)
    return "Открываю Steam" if lang == "ru" else "Opening Steam"
