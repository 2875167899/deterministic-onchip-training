# tools — optional single-GPU calibration

`gpu_calibration.py` measures the memory model's two main constants against a real
PyTorch/AdamW run. It is a **calibration** (formula vs measured tensors), not a
validation of a deterministic on-chip accelerator.

Requires PyTorch with CUDA (not part of the default requirements). Run:

```
python tools/gpu_calibration.py
```

## Results on an RTX 3060 Laptop (6 GB), torch 2.11.0+cu128

Per-parameter bytes (MLP, P = 2.1M):
- fp32 AdamW: weights 4.00 B/param, grads 4.00, optimizer 8.00 (exp_avg 4 + exp_avg_sq 4) -> **16.00 B/param**
- fp16 AdamW: weights 2.00, grads 2.00, optimizer 4.00 -> 8.00 B/param
  (the 16P identity assumes fp32 master/states on top of 16-bit weights, as in ZeRO)

Activation (2-layer Transformer, B=4, T=512, d=256, nhead=4, H'=1024, vocab=4096, P=3.68M):
- forward saved-tensor bytes: **86.2 MB** without checkpointing, **12.6 MB** with checkpointing
- our formula `a_tok = 20H + 6H' + 2T*N_h = 15,360 B/token/layer` -> A = 62.9 MB for this setting
  (measured saved / formula = 1.37x without ckpt)
- the checkpointed case measures 12.6 MB vs the idealised `a_tok=2H` (2.1 MB): PyTorch's
  checkpoint saves more than just the layer input, so the idealised figure is a lower bound.
- peak CUDA memory: 225.9 MB (no ckpt) vs 175.4 MB (ckpt)

Multi-config activation sweep (saved / formula A):

| B | T | d | L | H' | saved (MB) | A (MB) | ratio |
|---|---|---|---|---|---|---|---|
| 2 | 256 | 128 | 1 | 512 | 7.9 | 3.4 | 2.31 |
| 2 | 512 | 256 | 2 | 512 | 37.8 | 25.2 | 1.50 |
| 4 | 512 | 256 | 2 | 1024 | 86.2 | 62.9 | 1.37 |
| 4 | 512 | 256 | 2 | 2048 | 123.9 | 88.1 | 1.41 |
| 2 | 1024 | 256 | 2 | 1024 | 86.2 | 79.7 | 1.08 |
| 4 | 512 | 256 | 4 | 1024 | 163.9 | 125.8 | 1.30 |
| 2 | 512 | 512 | 2 | 2048 | 109.2 | 62.9 | 1.74 |

The script sweeps **20** configurations (the first seven were the original set). Across all
20 the ratio ranges from 1.08 to 3.16 (median 1.64): the formula is a lower bound, not a
tight predictor.

Interpretation: the 16 bytes/parameter total matches; the decomposition differs by
precision/implementation (fp32: 4/4/8 vs the 2/2/12 mixed-precision convention). The
activation formula is within ~1.4x of PyTorch's saved tensors on this small Transformer.

## `combo_check.py` — LoRA × gradient checkpointing (diagnostic)

Small Transformer (vocab 4096, d=256, 4 heads, 2 layers, H'=1024, B=4, T=512).
Peak is `torch.cuda.max_memory_allocated` after one AdamW step.

| config | peak (MB) | W (MB) | G (MB) | O (MB) | saved (MB) |
|---|---:|---:|---:|---:|---:|
| baseline | 217.4 | 14.7 | 14.7 | 29.4 | 86.2 |
| LoRA (FFN) | 205.3 | 14.9 | 0.2 | 0.3 | 465.3 |
| ckpt | 175.4 | 14.7 | 14.7 | 29.4 | 12.6 |
| LoRA+ckpt | 174.6 | 14.9 | 0.2 | 0.3 | 10.5 |

- State terms compose as expected: LoRA removes G/O, checkpoint leaves state untouched;
  state(LoRA+ckpt) = state(LoRA).
- Peak memory deltas do **not** add exactly: LoRA -12.1, ckpt -41.9, additive prediction
  -54.0, actual (both) -42.8, residual 11.2 MB.
- The naive LoRA wrapper also increases saved activation tensors (465 MB), so it is not a
  clean "single-term" intervention. Treat this script as a diagnostic, not as evidence for
  the composition law in real implementations.

## `combo_check_peft.py` — peft LoRA × checkpointing (cleaner diagnostic)

Two-layer GPT-2 (vocab 2048, d=256, 4 heads, H'=1024, T=512, batch 4; 2.30M
parameters), standard HuggingFace peft LoRA r=8 on c_attn/c_proj/c_fc.

| config | peak (MB) | W (MB) | G (MB) | O (MB) | saved (MB) |
|---|---:|---:|---:|---:|---:|
| baseline | 210.0 | 8.9 | 8.9 | 17.9 | 170.6 |
| LoRA | 214.6 | 9.2 | 0.3 | 0.5 | 165.8 |
| ckpt | 129.9 | 8.9 | 8.9 | 17.9 | 44.6 |
| LoRA+ckpt | 128.3 | 9.2 | 0.3 | 0.5 | 42.5 |

- State terms behave as expected: LoRA removes G/O; checkpoint does not touch state;
  state(LoRA+ckpt) = state(LoRA).
- Peak-memory deltas: LoRA **+4.6** MB, ckpt **−80.2** MB; additive prediction −75.6 MB,
  actual (both) −81.8 MB, residual **−6.2 MB (3% of baseline)**.
- LoRA alone raises peak memory slightly even though its state shrinks: adapter
  autograd/temporary storage masks the state reduction. This is implementation-level
  behaviour outside the five-term model.
- Result is reproducible across repeated runs on the same GPU.


## `account.py` — small CLI for the model

```
python tools/account.py --list
python tools/account.py --model 6.74 --chips 1024 --mode lora16_fp16 --shard zero3
python tools/account.py --model 6.74 --min-chips --mode full_fp16 --shard zero3
```

Prints the model shape, the chosen layout, the five memory terms, feasibility, the
binding constraint, and the step time. Uses the same `model/` code as the paper.
