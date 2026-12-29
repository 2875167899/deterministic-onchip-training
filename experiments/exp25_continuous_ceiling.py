"""
Continuous-shape sensitivity of the training ceilings.

The paper's headings use the eleven preset Transformer configurations.  This
script linearly interpolates (L, H, H', N_h) between adjacent configurations
(101 points per interval), re-runs the 1024-chip fit test, and reports the
largest fitting parameter count.  It is an appendix-level sensitivity, not the
primary result: the interpolated family is one arbitrary choice.
"""
import os, sys
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
import modelcfg, resmodel

B, T, N = 2e6, 2048, 1024
cfgs = modelcfg.configs()
cands = []
for a, b in zip(cfgs[:-1], cfgs[1:]):
    for t in np.linspace(0, 1, 101):
        L = round(a['L'] + (b['L'] - a['L']) * t)
        H = round(a['H'] + (b['H'] - a['H']) * t)
        Hp = round(a['Hp'] + (b['Hp'] - a['Hp']) * t)
        Nh = max(1, round(a['N'] + (b['N'] - a['N']) * t))
        cands.append(dict(P=modelcfg.param_count(L, H, Hp),
                          L=L, H=H, Hp=Hp, N=Nh, vocab=modelcfg.VOCAB))
cands = sorted(cands, key=lambda c: c['P'])

stacks = [('Full+Adam', 'full_fp16', 'adam_fp32', 'none', 1.74),
          ('Full+ZeRO-3+Adafactor', 'full_fp16', 'adafactor', 'zero3', 13.02),
          ('LoRA+ZeRO-3', 'lora16_fp16', 'adam_fp32', 'zero3', 65.28)]
print("continuous interpolation between the eleven configurations (N=1024)")
for nm, mode, opt, sh, discrete in stacks:
    fit = [c for c in cands if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, sh) <= N]
    mx = max(fit, key=lambda c: c['P'])
    print(f"{nm:24s} discrete {discrete:7.2f}B   continuous {mx['P']/1e9:7.2f}B")
