# jarvis-lora — the fine-tuned stylizer adapter

Tracked artifacts (small, reproducible from `train_lora.py`):

| File | What it is |
|---|---|
| `adapter_config.json` | LoRA hyperparameters — rank 16, alpha 32, dropout 0.05, targets 7 Qwen linear projections (q/k/v/o/gate/up/down proj) |
| `trainer_state.json` | Full training log from the best checkpoint — every logged loss value, eval metrics, grad norms |
| `chat_template.jinja` | Chat template applied to each row before tokenization |

Not tracked (74 MB, regenerable):

| File | How to get it |
|---|---|
| `adapter_model.safetensors` | Run `python train_lora.py` from the repo root. Takes ~6 min on an RTX 3060 12 GB. Reproducible: fixed `seed=42`, fixed dataset (`data/train.jsonl` + `data/val.jsonl`), fixed hyperparameters — same result to within numerical noise. |

## Verified training results

From `trainer_state.json` (best checkpoint, epoch 2 out of 3):

| Metric | Value |
|---|---|
| `eval_loss` (best) | **0.2561** |
| `eval_mean_token_accuracy` (best) | **0.9352** (93.5%) |
| Training time | 6 min 24 s on RTX 3060 |
| Base model | `Qwen/Qwen2.5-1.5B-Instruct` |
| Trainable parameters | 18,464,768 (1.18% of base) |
| Effective batch size | 8 (2 × 4 grad accumulation) |
| Optimizer | `paged_adamw_8bit` |
| LR schedule | cosine, 20-step warmup, peak `2e-4` |

## Independently verifiable

`eval_stylizer.py` (repo root) re-loads the adapter, runs it over `data/val.jsonl`, and prints token accuracy computed independently from the trainer. Numbers match the values above to within tokenizer/padding noise. Run:

```
python eval_stylizer.py
```

## Full checkpoint chain (not tracked)

Training saves per-epoch checkpoints in `checkpoint-64/`, `checkpoint-128/`, `checkpoint-192/`. Each is ~150 MB (adapter + optimizer state + tokenizer). The top-level files are a copy of the best checkpoint (`load_best_model_at_end=True` with `metric_for_best_model="eval_loss"`, which selected epoch 2).
