import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""Chip count vs step time and cost-proxy for 6.74B LoRA+ZeRO-3."""
import numpy as np, matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt
import modelcfg, resmodel

c = [x for x in modelcfg.configs() if abs(x['P']/1e9 - 6.74) < 0.05][0]
B, T = 2e6, 2048
Ns = [128, 256, 512, 1024, 2048, 4096]
rows = []
for N in Ns:
    r = resmodel.best(c, 'lora16_fp16', N, B, T,
                      optimizer='adam_fp32', shard='zero3')
    if not r:
        print(f"N={N}: infeasible"); continue
    used = r['stages'] * r['tp'] * r['dp']
    t_ms = r['T_step'] * 1e3
    nt = used * r['T_step'] * 1e3                 # chip*ms
    e_kj = used * resmodel.HW['power_w'] * r['T_step'] / 1e3   # kJ
    rows.append((N, used, t_ms, nt, e_kj))
    print(f"N={N:5d} used={used:5d}  T={t_ms:8.1f} ms  N*T={nt:10.1f}  E={e_kj:7.1f} kJ")

Ns_ = np.array([r[0] for r in rows], float)
T_   = np.array([r[2] for r in rows])
NT_  = np.array([r[3] for r in rows])
E_   = np.array([r[4] for r in rows])

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.8))
a1.loglog(Ns_, T_, 'o-', color='#1f77b4', lw=1.8, ms=5, label='step time')
a1.loglog(Ns_, T_[0] * Ns_[0] / Ns_, '--', color='#888', lw=1.2, label='$\\propto 1/N$')
a1.set_xlabel('chips N', fontsize=10)
a1.set_ylabel('step time (ms)', fontsize=10)
a1.set_title('step time vs N', fontsize=10)
a1.grid(alpha=.3, which='both'); a1.legend(fontsize=8)

a2.plot(Ns_, NT_, 'o-', color='#1f77b4', lw=1.8, ms=5, label='$N_u \\cdot T_{step}$ (chip·ms)')
a2.set_xscale('log')
a2.set_xlabel('chips N', fontsize=10)
a2.set_ylabel('$N_u \\cdot T_{step}$ (chip·ms)', fontsize=10, color='#1f77b4')
a2.tick_params(axis='y', colors='#1f77b4')
a2.set_ylim(0, NT_.max() * 1.6)
a2.grid(alpha=.3)
a2b = a2.twinx()
a2b.plot(Ns_, E_, 's--', color='#d62728', lw=1.5, ms=4, label='energy per step (kJ)')
a2b.set_ylabel('energy per step (kJ)', fontsize=10, color='#d62728')
a2b.tick_params(axis='y', colors='#d62728')
a2.set_title('cost proxy and energy vs N', fontsize=10)
h1, l1 = a2.get_legend_handles_labels(); h2, l2 = a2b.get_legend_handles_labels()
a2.legend(h1+h2, l1+l2, fontsize=7.5, loc='lower right')

plt.tight_layout()
plt.savefig(os.path.join(FIGDIR, 'fig10_ncost.pdf'), bbox_inches='tight')
print('-> figures/fig10_ncost.pdf')
