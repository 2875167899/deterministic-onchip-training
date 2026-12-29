# Literature anchor table (WP1, in progress)

Status: 2026-12-29, **closed**. Sources screened: ZeRO, FSDP, Megatron-LM, Llama 3.
**No fully qualified measured per-GPU memory anchor was found** (ZeRO Table 1 is the same
16P identity; Table 2's measured model sizes could not be aligned; FSDP reports figures
without tabulated values; Megatron-LM has no memory table; Llama 3 has no per-GPU memory).
The only published check we use is the ZeRO Table 1 consistency check (Appendix F).
We do not claim external validation.

## Sources examined

| Source | What it reports | Can it serve as an external anchor? |
|---|---|---|
| ZeRO, SC'20 (arXiv:1910.02054), Table 1 | Per-device **model-state** memory for 7.5B/128B/1T models as a function of DP degree for Pos/Pos+g/Pos+g+p. | **Analytic table**, not measurement. Its numbers follow from the same 16P identity; useful only as a published consistency check. |
| ZeRO Table 2 | "Measured model size" vs analytical max, e.g. Baseline 1.3B → ZeRO-DP (Pos) 6.2B at 64 GPUs, 20B → 100B at 1024 GPUs. | Potentially usable **measured** anchor; needs reconstructing model shape, batch, sequence length and the ZeRO-OS setup. Not aligned yet. |
| FSDP, arXiv:2304.11277 | Peak-memory figures (GB) for A100 runs; no text table of per-GPU memory. | Needs reading from figures; not extracted yet. |
| Megatron-LM, arXiv:2104.04473 | Throughput/weak-scaling tables; no per-GPU memory table in the text. | Not usable for memory anchors as-is. |
| Llama 3, arXiv:2407.21783 | GPU count, MFU (38–43%), batch (16M tokens). | Not a memory anchor (no per-GPU memory reported). |

## A published consistency check from ZeRO Table 1

Our 16P identity gives, for a 7.5B model,

- DP = 1, no sharding: `16 × 7.5e9 = 120 GB` — ZeRO Table 1: **120 GB**.
- DP = 64, Pos+g+p (ZeRO-3): `16 × 7.5e9 / 64 = 1.875 GB` — ZeRO Table 1: **1.88 GB**.
- DP = 64, Pos (ZeRO-1): `2P + 2P + 12P/64 = 31.4 GB` — ZeRO Table 1: **31.4 GB**.
- DP = 64, Pos+g (ZeRO-2): `2P + 2P/64 + 12P/64 = 16.6 GB` — ZeRO Table 1: **16.6 GB**.

These match exactly, but they are the same 16P algebra: this is a **consistency check against a
published table**, not an independent measurement. It should be reported as such (and not as
"external validation").

## Next steps

1. Align 2–3 points from ZeRO Table 2 (measured model sizes) with an explicit shape, batch,
   sequence length, precision, hardware capacity (V100 32GB) and ZeRO-OS setting.
2. Decide whether FSDP's peak-memory figures can be digitised into a usable point.
3. Build the final comparison table: `source | model | batch | seq | stack | hw | reported | predicted | error`.
   Only fully specified rows go in the main table; the rest stay in a "partial" section.


## Attempt: ZeRO Table 2 measured model sizes

Setup attempted: 32GB V100, MP=1, 64 GPUs (DP=64), ZeRO-1 (Pos), 7.5B model
family, batch 32 x seq 1024; our resource model with the default buffer factor
(2) predicts a maximum fitting size near 3.1B on the eleven-config grid, while
ZeRO reports a measured 6.2B. The gap is dominated by the C-level buffer
(buffers of 2x gradients) and by activation/recompute accounting; it is not a
like-for-like comparison yet. With `buf_mult <= 0.25` our model would accept
the 6.74B grid point, so the default buffer factor is conservative relative
to ZeRO-OS's measured model size. This remains an open calibration question;
do not use Table 2 as an anchor without aligning the config.
