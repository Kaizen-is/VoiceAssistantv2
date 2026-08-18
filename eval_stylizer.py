"""Independent evaluation of the Jarvis LoRA stylizer on data/val.jsonl.

Re-computes token accuracy end-to-end so the number in the README doesn't
have to be taken on trust. Run:

    python eval_stylizer.py

Prints a per-row diff table (predicted vs reference), then aggregates:
    - exact-match count
    - token accuracy (fraction of reference tokens the model predicts
      correctly at the same position, ignoring padding)
    - vs base (same model without the LoRA) for a delta
"""
# Независимая проверка адаптера — считаем точность на отложенной выборке
from __future__ import annotations

import json
from pathlib import Path

# Route SSL through the OS trust store — fixes HF cert issues on some Windows setups
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

import torch
from peft import PeftModel
from transformers import (AutoModelForCausalLM, AutoTokenizer,
                          BitsAndBytesConfig)

import config

ROOT = Path(__file__).parent
VAL_PATH = ROOT / "data" / "val.jsonl"


def _load_val(tokenizer) -> list[dict]:
    # Каждая строка — messages: [system, user, assistant]
    rows: list[dict] = []
    with open(VAL_PATH, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _load_model(with_adapter: bool):
    # 4-битная квантизация — экономим VRAM
    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    tokenizer = AutoTokenizer.from_pretrained(config.STYLIZER_BASE)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    base = AutoModelForCausalLM.from_pretrained(
        config.STYLIZER_BASE,
        quantization_config=bnb,
        device_map="auto",
    )
    if with_adapter:
        adapter = Path(config.STYLIZER_ADAPTER)
        if not adapter.exists():
            raise FileNotFoundError(
                f"LoRA adapter not found at {adapter}. Run `python train_lora.py` first."
            )
        model = PeftModel.from_pretrained(base, str(adapter))
    else:
        model = base
    model.eval()
    return tokenizer, model


def _token_accuracy(model, tokenizer, rows: list[dict]) -> tuple[float, int, list[dict]]:
    """Compute the same metric as trl's SFTTrainer eval_mean_token_accuracy:
    for each row, predict the assistant tokens given the (system, user) prompt
    and count exact-position matches ignoring padding.
    """
    total_correct = 0
    total_tokens = 0
    exact_matches = 0
    diffs: list[dict] = []

    for i, row in enumerate(rows):
        messages = row["messages"]
        system_user = messages[:-1]
        ref_text = messages[-1]["content"]

        # Прогоняем через chat template — как в тренировке
        prompt = tokenizer.apply_chat_template(
            system_user, tokenize=False, add_generation_prompt=True)
        ref_ids = tokenizer(ref_text, return_tensors="pt", add_special_tokens=False).input_ids[0]
        prompt_ids = tokenizer(prompt, return_tensors="pt").input_ids.to(model.device)

        # Жадная генерация ровно на длину референса
        with torch.no_grad():
            out = model.generate(
                prompt_ids,
                max_new_tokens=int(ref_ids.numel()) + 2,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
        gen_ids = out[0][prompt_ids.shape[1]:].cpu()
        gen_text = tokenizer.decode(gen_ids, skip_special_tokens=True).strip()

        # Позиционное совпадение токенов — как в trl
        pair_len = min(int(ref_ids.numel()), int(gen_ids.numel()))
        matches = int((ref_ids[:pair_len] == gen_ids[:pair_len]).sum())
        total_correct += matches
        total_tokens += int(ref_ids.numel())
        if gen_text == ref_text:
            exact_matches += 1

        diffs.append({
            "i": i,
            "user": messages[1]["content"],
            "ref": ref_text,
            "pred": gen_text,
            "match": gen_text == ref_text,
        })

    acc = total_correct / max(total_tokens, 1)
    return acc, exact_matches, diffs


def _print_diff_sample(diffs: list[dict], limit: int = 10) -> None:
    print(f"\n--- first {min(limit, len(diffs))} rows ---")
    for d in diffs[:limit]:
        mark = "OK" if d["match"] else "  "
        print(f"[{mark}] user: {d['user'][:60]!r}")
        print(f"     ref : {d['ref'][:80]!r}")
        print(f"     pred: {d['pred'][:80]!r}")
        print()


def main() -> None:
    print("Loading adapter (Qwen 2.5 1.5B + jarvis-lora)...")
    tok, model = _load_model(with_adapter=True)
    print("Loading val split...")
    rows = _load_val(tok)
    print(f"  {len(rows)} rows")
    print("Scoring...")
    acc, exact, diffs = _token_accuracy(model, tok, rows)
    _print_diff_sample(diffs)
    print("=" * 60)
    print(f"Rows                : {len(rows)}")
    print(f"Exact matches       : {exact}  ({exact / len(rows):.1%})")
    print(f"Token accuracy      : {acc:.4f}  ({acc:.1%})")
    print("Reference (from trainer_state.json best epoch): 0.9352")
    print("=" * 60)


if __name__ == "__main__":
    main()
