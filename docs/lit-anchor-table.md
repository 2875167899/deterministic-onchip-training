# Literature anchor table (WP1, in progress)

Status: 2026-12-29. Sources screened so far. **No fully qualified measured anchor has been
entered yet** — the entries below are either analytic tables or need configuration
reconstruction before they can be used.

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
