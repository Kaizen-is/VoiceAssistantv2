# Jarvis Voice Assistant

Bilingual (Russian/English) desktop voice assistant for Windows, built as an
AI/ML course project.

**Stack:**
- Wake word: `openWakeWord` (pre-trained `hey_jarvis`, ~2 MB, always-on)
- STT: `faster-whisper` small (multilingual, GPU, auto RU/EN)
- LLM: OpenAI API (`gpt-4o-mini` by default) with function calling
- Stylizer: Qwen 2.5 1.5B + LoRA (rank 16, 4-bit nf4) — rewrites raw skill output in Jarvis's voice
- TTS: `OmniVoice` 0.6B with zero-shot voice cloning from a fixed per-language reference clip
- Skills: 24 Python functions across apps, web, system, volume, desktop, gaming, messaging

## Setup (Windows, one time)

Requires **Python 3.11** (see [Troubleshooting](#troubleshooting) for why 3.13 doesn't work) and an NVIDIA GPU (RTX 3060 or better recommended).

```powershell
# 1. Create a virtual environment (Python 3.11 required)
python3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install PyTorch with CUDA first (OmniVoice + Whisper both use it)
pip install torch==2.8.0+cu128 torchaudio==2.8.0+cu128 --extra-index-url https://download.pytorch.org/whl/cu128

# 3. Install everything else
pip install -r requirements.txt

# 4. Get an OpenAI API key at https://platform.openai.com/api-keys
copy .env.example .env
# Then edit .env and paste your key on the OPENAI_API_KEY= line

# 5. Generate the two fixed voice reference clips (one-shot, ~5 s)
python generate_ref_voices.py
```

That's it. `assets/ref_en.wav` and `assets/ref_ru.wav` are the fixed voice identity — every runtime TTS call clones from them.

## Run

```powershell
python main.py
```

First launch downloads model weights (~2 GB total) into your user cache. After
that, startup takes about 10 seconds. Say **"Hey Jarvis"** then your command.

## Fine-tune the response stylizer (optional)

The stylizer rewrites raw skill output in Jarvis's voice ("sir"/"сэр", ≤20 words)
before TTS. The trained adapter's small artifacts (`adapter_config.json`,
`trainer_state.json`, `chat_template.jinja`) are checked in under
`models/jarvis-lora/`. The 74 MB weight file is git-ignored — regenerate with:

```powershell
# 1. Build/refresh the dataset (already checked in, safe to re-run)
python data/build_dataset.py

# 2. Fine-tune Qwen 2.5 1.5B with LoRA (4-bit nf4, ~5-6 GB VRAM, ~6 min on RTX 3060)
python train_lora.py

# 3. (Optional) Verify token accuracy on the val set
python eval_stylizer.py
```

`main.py` picks up the adapter on next run. If the weight file is missing,
Jarvis just speaks the raw skill string (soft fallback, still works).

## Run tests

```powershell
pytest tests/
```

16 tests cover the dispatcher, web/system/apps skills, and the schema/skill
consistency check. No network, no GPU, no audio. Sub-second runtime.

## Privacy

- **Your voice audio never leaves the machine.** Whisper (STT) runs locally on your GPU.
- **The transcript text is sent to OpenAI** for tool routing. That's one HTTP request per command, containing only what you said (transcribed). OpenAI's usage policy applies to that text.
- **Everything else is local**: wake word, stylizer (Qwen LoRA), TTS (OmniVoice).
- **No microphone audio, screenshots, or file contents are ever sent** anywhere by Jarvis.

If you want a fully local setup, swap the `LLM` class in `jarvis/llm.py` for
`llama-cpp-python` — the interface is the same (returns a tool name + args or
plain text).

## Safety — actions with side effects

Some skills change your system state. They run automatically when the LLM
routes to them; no per-command confirmation prompt. Awareness matters:

| Skill | Side effect | How to disable |
|---|---|---|
| `open_application`, `launch_game`, `open_steam` | Starts a program | Restrict `ALIASES` and `EXPLICIT_PATHS` in `jarvis/skills/apps.py` |
| `close_application` | Force-kills a process (unsaved work is lost) | Remove entry from `SKILLS` in `jarvis/dispatcher.py` |
| `type_text` | Types into the currently focused window | Remove entry; requires `keyboard` package |
| `lock_screen` | Locks Windows workstation | Remove entry |
| `send_telegram` | Opens Telegram + presses Enter to send a message | Remove entry, or use `open_telegram_chat` instead |
| `set_volume`, `mute`, `unmute` | Changes system audio | Remove entry |
| `take_screenshot` | Saves a PNG to Desktop | Remove entry |

The dispatcher prints `[!!] risky action:` before executing any of these
so you have a visible trail in the log. To remove a skill entirely, delete its
entry from both `SKILLS` and `TOOL_SCHEMAS` in `jarvis/dispatcher.py`.

**Only apps in the ALIASES/EXPLICIT_PATHS allowlist can be launched.** An
unknown `app_name` from the LLM is rejected (this closes the previous
`shell=True` injection surface).

## Try it

**English:**
- "Hey Jarvis, open Chrome"
- "Hey Jarvis, what day is today?"
- "Hey Jarvis, set volume to 30"
- "Hey Jarvis, take a screenshot"
- "Hey Jarvis, launch CS2"
- "Hey Jarvis, type: hello from Jarvis"
- "Hey Jarvis, send a Telegram to durov saying hi"

**Russian:**
- "Джарвис, открой блокнот"
- "Джарвис, сколько заряда батареи?"
- "Джарвис, запусти доту"
- "Джарвис, сделай скриншот"
- "Джарвис, открой загрузки"

## Adding a new command

1. Write a Python function in the appropriate file under `jarvis/skills/`
   (accept `lang: str = "en"` as a kwarg, return a short string in that language).
2. Register it in two places inside `jarvis/dispatcher.py`:
   - Add to the `SKILLS` dict: `"my_skill": my_module.my_skill,`
   - Add its JSON schema to `TOOL_SCHEMAS`.

That's it. The LLM picks it up on the next call.

## Project layout

```
JarvisAssistant/
├── main.py                       # entry loop
├── config.py                     # tune model sizes, thresholds, paths here
├── requirements.txt
├── train_lora.py                 # LoRA fine-tune script
├── generate_ref_voices.py        # one-shot: synthesize ref_en/ref_ru
├── eval_stylizer.py              # eval: token accuracy on val set
├── .env                          # your OPENAI_API_KEY (git-ignored)
├── assets/
│   ├── ref_en.wav                # EN voice reference (auto-generated)
│   └── ref_ru.wav                # RU voice reference (auto-generated)
├── data/
│   ├── build_dataset.py          # dataset builder
│   ├── *_personality.jsonl       # hand-written seed examples
│   ├── *_styling.jsonl
│   ├── train.jsonl               # 508 rows
│   └── val.jsonl                 # 56 rows
├── models/jarvis-lora/           # LoRA training artifacts (adapter weights git-ignored)
├── jarvis/
│   ├── audio_io.py               # mic + speaker
│   ├── wake_word.py              # openWakeWord
│   ├── stt.py                    # faster-whisper
│   ├── llm.py                    # OpenAI tool calling
│   ├── tts.py                    # OmniVoice, language-aware ref
│   ├── stylize.py                # Qwen + Jarvis LoRA
│   ├── dispatcher.py             # SKILLS registry + tool schemas
│   └── skills/
│       ├── apps.py               # open/close applications (allowlisted)
│       ├── web.py                # YouTube, Google, URLs
│       ├── system.py             # time, date, CPU, battery
│       ├── volume.py             # system volume
│       ├── desktop.py            # type, screenshot, media keys, lock, folders
│       ├── gaming.py             # Steam launcher + game shortcuts
│       └── messaging.py          # Telegram deep-link messaging
├── tests/                        # pytest suite
└── docs/                         # defense pack: dev log, worksheet, slides, evidence
```

## Troubleshooting

- **`FileNotFoundError: assets/ref_en.wav`** — run `python generate_ref_voices.py` once.
- **Python 3.13 install fails on `numpy<2` or `av<13`** — those pins have no 3.13 wheels on Windows. Use Python 3.11. `uv python install 3.11` if you don't have it.
- **`CERTIFICATE_VERIFY_FAILED` from HuggingFace / OpenAI** — this machine's SSL trust store may not include the CA. `pip install truststore` (already in requirements); the fix is baked into entry points.
- **CUDA / GPU not detected** — verify `python -c "import torch; print(torch.cuda.is_available())"` returns `True`. If not, reinstall PyTorch with the cu128 wheel per step 2 above. As a fallback, set `WHISPER_DEVICE = "cpu"` and `WHISPER_COMPUTE = "int8"` in `config.py` (STT works on CPU; the stylizer needs GPU).
- **Wake word triggers on random speech** — raise `WAKE_THRESHOLD` in `config.py` (e.g., `0.6` or `0.65`).
- **Wake word never triggers** — lower it slightly, or check your default mic in Windows Sound settings.
- **`Stylizer disabled: FileNotFoundError`** — you haven't trained the adapter yet. See "Fine-tune the response stylizer" above. Jarvis still works, just speaks raw skill strings.
- **`type_text` types into the wrong window** — click the target window (e.g., Notepad) to focus it *before* issuing the command; keyboard input goes to whichever window has focus when Jarvis runs the skill.

## Licenses & credits

- **This project's code:** MIT (see [`LICENSE`](LICENSE)).
- **OmniVoice** (k2-fsa) is **CC-BY-NC 4.0** — non-commercial only. Fine for a course project; swap the TTS backend if you need commercial use.
- **Qwen 2.5** (Alibaba), **faster-whisper**, **openWakeWord**, **OpenAI SDK**, **truststore**: all Apache 2.0 or MIT.
- **edge-tts** (Microsoft neural voice endpoint) — GPL-3.0, used only in `generate_ref_voices.py`.
