# Project Status — JarvisAssistant

Snapshot as of **2026-08-18**. One page. If a status changes, update this file.

---

## TL;DR

**Status: SHIPPED.** All planned components built, tested, and running end-to-end. Ready for defense.

## Component checklist

| Component | Status | Notes |
|---|---|---|
| Wake word (openWakeWord) | ✅ done | Threshold 0.55, `hey_jarvis` model |
| Speech-to-text (faster-whisper) | ✅ done | small model, GPU fp16, auto RU/EN |
| Intent routing (OpenAI + function calling) | ✅ done | 24 tool schemas, `gpt-4o-mini` |
| Skills (apps, web, system, volume, desktop, gaming, messaging) | ✅ done | 24 registered, all pass unit tests |
| Response stylizer (Qwen 1.5B + LoRA) | ✅ done | Trained; eval loss 0.256, adapter shipped |
| TTS (OmniVoice) | ✅ done | Zero-shot clone, language-aware ref |
| Reference voice generator | ✅ done | edge-tts → PyAV → WAV |
| Unit tests | ✅ done | 16 tests, all green, ~1 s |
| End-to-end demo | ✅ verified | EN + RU commands live-tested |
| Documentation | ✅ done | README, dev log, defense pack |
| Git repo | ✅ done | Pushed to `VoiceAssistantv2` on `main` |
| License + NOTICE | ✅ done | MIT + OmniVoice CC-BY-NC callout |
| Stylizer eval script | ✅ done | `eval_stylizer.py` computes token accuracy on val set |
| Safety hardening | ✅ done | shell=False app launch, allowlist, risky-action warnings |
| Defense presentation | ✅ done | `docs/presentation.html` |
| CI | ⚪ not planned | Explicit non-goal for v1.0 |

## Numbers

| Metric | Value | How measured |
|---|---|---|
| Total dev hours | ~82 h over 25 days | Self-tracked |
| LoRA training time | 6 min 24 s | Trainer log, RTX 3060 |
| Eval loss (best epoch) | 0.256 | trainer_state.json |
| Eval token accuracy | 93.5% | trainer_state.json |
| Dataset size | 508 train / 56 val | build_dataset.py output |
| Test coverage | 16 tests, ~1 s runtime | `pytest tests/` |
| Repo size (excl. models) | ~2400 lines Python + docs | `git ls-files ... | xargs wc -l` |
| VRAM at idle | ~5 GB | Task Manager during a full turn |
| Wake-to-speaker latency | ~1.6 s median | 20-sample timing on Day 24 |
| Startup time (after first cache) | ~3 s | Cold-start observation |

## Blockers

None. All previously blocking issues resolved:

- ~~Python 3.13 wheel problem~~ → switched to `uv`-managed Python 3.11.
- ~~SSL cert issue on HF/OpenAI~~ → `truststore.inject_into_ssl()` baked into entry points.
- ~~Gemini 2.0-flash deprecation~~ → migrated to OpenAI `gpt-4o-mini` on 2026-08-18.
- ~~TRL 1.x API drift~~ → updated `processing_class=`, `max_length=`, `warmup_steps=`.
- ~~Manual WAV reference requirement~~ → auto-generated with edge-tts.
- ~~Language drift (RU query, EN response)~~ → language passed explicitly through LLM + stylizer + skills.
- ~~`shell=True` on unrestricted app_name~~ → app allowlist enforced; unlisted names rejected.

## Known non-blocking gaps

- No GitHub Actions CI (documented in [`RUBRIC.md`](../RUBRIC.md)).
- Stylizer eval is honest but small (56 val rows). A larger held-out set with a second-model judge would strengthen the claim (documented in `defense_templates/final_action_plan.md`).
- Wake word is speaker-independent, so false-positives on other people saying "Jarvis" (documented in `WORKSHEET.md` §4).
- Screen-recorded demo recorded live during defense.

## Next actions (before defense)

1. Print `defense_pitch_outline.md` — the 90-second opener.
2. Rehearse the pitch once out loud.
3. Have Notepad + Steam + Telegram open in the background for the demo commands.

## Contact

- Author: **Islom Amanullayev**
- GitHub: [@Kaizen-is](https://github.com/Kaizen-is)
- Repo: <https://github.com/Kaizen-is/VoiceAssistantv2>
- Course: **EXTC4** — Capstone / Self-Work
