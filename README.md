# Resource Accounting and Design-Space Analysis for Training on Deterministic On-Chip Accelerators

Artifact for the mini-project paper of the same title:

> **Resource Accounting and Design-Space Analysis for Training on Deterministic On-Chip Accelerators**
> `paper/paper.pdf` (IEEE double-column, IEEEtran)

The work quantifies the **training resource requirements** of a class of deterministic
on-chip accelerators — no caches, no hardware arbitration, compile-time static
scheduling, no off-chip DRAM — and characterizes the design space around them. It is an
**analytic resource-accounting study**: it does not train a decoder model (only a
two-layer MLP sanity check in §V-K) and makes no claim about convergence or accuracy.

## Repository layout

```
model/         the resource-accounting model + self-checks
experiments/   scripts that produce every figure and table of the paper
figures/       vector figures (PDF), named by the paper's figure number (fig01…fig10)
paper/         paper.tex, paper.pdf, IEEEtran.cls
docs/          working notes (Chinese) + course requirements summary
run_all.sh     re-run validation and all experiments
tools/         optional single-GPU calibration (requires torch) + account.py CLI
```

## The model

| file | what it does |
|---|---|
| `model/modelcfg.py` | 11 dense decoder-only Transformer configurations, 0.08B–65.28B: `P = L(4H² + 3HH′) + 2VH`; LoRA/BitFit/Prefix/Adapter trainable fractions |
| `model/resmodel.py` | the resource model: per-chip memory `W + G + O + A + Buf`, compute time, interconnect time (TP/PP/DP/ZeRO), energy; layout (`stages × tp × dp`) and microbatch search; `chips_needed()` |
| `model/gpu.py` | H100 baseline hardware parameters (same model applied) |
| `model/validate.py` | two self-checks: layout invariants and hand-computed terms |

## Reproducing

Requirements: Python ≥ 3.10 (tested on 3.10 and 3.12), `numpy`, `matplotlib` (no hardware access). See `requirements.txt`.

```bash
python3 model/validate.py     # two self-checks
bash run_all.sh               # re-run all experiments (rewrites figures/)
```

The paper:

```bash
cd paper && pdflatex paper.tex && pdflatex paper.tex    # needs IEEEtran.cls (included)
```

## Experiment → paper artifact

| script | paper artefact |
|---|---|
| `exp16_budget.py` | Fig. 1 — memory budget decomposition (11 model sizes) |
| `exp17_taxonomy.py` | Fig. 2 / Table I — technique taxonomy (per-term reduction factors) |
| `exp4_techniques.py` | Fig. 3 — 18 technique configurations at the illustrative 1024-chip setting |
| `exp5_peeling.py` | Fig. 4 — peeling the onion (bottleneck ends at A at the fixed layout) |
| `exp7b_pareto.py` | Fig. 5 — memory–time Pareto front |
| `exp1_phase.py` | Fig. 6 — phase diagram (T × mode × model size) |
| `exp3_levers.py` | Fig. 7 — three levers |
| `exp8_boundary.py` | Fig. 8 — minimum chips vs parameter count |
| `exp20_mfu.py` | Fig. 9 — step-time ratio vs achieved H100 MFU |
| `exp22_n_cost.py` | Fig. 10 — chip count vs step time and cost-proxy |
| `exp23_checks.py` | Table VIII, H2 ceiling ratio, recomputation overhead, arithmetic-intensity proxy |
| `exp25_continuous_ceiling.py` | Appendix D — continuous-shape sensitivity of the 1024-chip ceilings |
| `exp6_interaction.py`, `exp6b_termwise.py` | §V-E — techniques are substitutable within a term, additive across terms |
| `exp11_gpu_baseline.py`, `exp13_normalization.py` | Table II — GPU baseline, per-dollar normalization |
| `exp15_sensitivity.py` | Table III — C-level assumption sensitivity |
| `exp18_design_inverse.py` | Table V — per-chip SRAM needed for a target model |
| `exp14_energy.py`, `exp19_compiler_headroom.py`, `exp21_cost_boundary.py` | supporting computations for §V–VI |
| `exp9_equivalence.py` | §V-K — recomputation gives bit-identical gradients; runs are bitwise reproducible |

## Headline numbers

- Full-parameter training with Adam needs **16 bytes/parameter** (2 weights + 2 gradients +
  12 optimizer), 8× the inference storage; optimizer state is ~58% of the budget.
- At the illustrative setting (1024 chips, batch 2M, T=2048): **1.74B** with
  full-parameter Adam, **13.0B** with ZeRO-3 + Adafactor, **65.3B** with LoRA + ZeRO-3.
- Techniques are **substitutable within one budget term, additive across terms**
  (term-wise prediction error 7.9% vs 29.0% for a multiplicative model).
- Cost-normalized: per dollar the accelerator gives **1.9× more FP16 FLOPs** (4.4× at the
  measured H100 MFU of 38–43%) but **34.7× less memory**.
- Compiler scheduling can recover at most about a third of the memory budget
  (activations, buffers, gradients).
- The model is checked by internal consistency tests only; it has no external training deployment to validate against.

## Notes

- Every constant is labelled (A) published specification, (B) derived formula, or
  (C) modelling choice; all C-level choices are swept in Table III.
- A single-GPU calibration of the memory constants (paper Appendix C) is reproducible
  with `tools/gpu_calibration.py` (requires torch with CUDA).
- `figures/` files are named by the paper's figure number (fig01…fig10); an earlier
  working name fig1_phase…fig9_mfu maps onto fig06_phase…fig09_mfu.
- `docs/` contains the Chinese working notes: outline, tables, captions, references,
  literature survey, and the design/experiment documents.

## License

- Code and figures: **MIT** (see `LICENSE`).
- The paper text (`paper/`): **CC BY 4.0** (https://creativecommons.org/licenses/by/4.0/).
