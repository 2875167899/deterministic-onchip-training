import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
Fig.2 · 三个杠杆：哪个最能推高内存墙？
四条线由「朴素」逐步加杠杆，看所需芯片数怎么掉。
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import modelcfg, resmodel

B, T = 2e6, 2048
M_LIST = [8, 16, 32, 64, 128, 256, 488]


INF = 10**9

def min_chips(c, mode, m_list, B=B, T=T):
    best = None
    for m in m_list:
        n = resmodel.chips_needed(c, mode, T, m, True, B)
        if n >= INF: continue
        if best is None or n < best:
            best = n
    return best if best is not None else INF


def main():
    cfgs = modelcfg.configs()
    Ps = np.array([c['P'] for c in cfgs]) / 1e9

    levers = [
        ('Naive (m=8, full bf16)',           lambda c: resmodel.chips_needed(c, 'full_fp16', T, 8, True, B)),
        ('+ microbatch scheduling (full bf16)', lambda c: min_chips(c, 'full_fp16', M_LIST)),
        ('+ LoRA r16 (bf16)',                 lambda c: min_chips(c, 'lora16_fp16', M_LIST)),
        ('+ int8 weights',                    lambda c: min_chips(c, 'lora16_int8', M_LIST)),
    ]

    curves, names = [], []
    for name, fn in levers:
        ys = [fn(c) for c in cfgs]
        curves.append(ys); names.append(name)

    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    styles = ['--', '-', '-', '-']
    colors = ['#999999', '#1f77b4', '#2ca02c', '#d62728']
    for ys, name, ls, col in zip(curves, names, styles, colors):
        yy = [y if y < INF else np.nan for y in ys]
        ax.plot(Ps, yy, ls=ls, color=col, marker='o', ms=4, lw=1.8, label=name)

    ax.axhline(576, color='#555', lw=1.0, ls=':')
    ax.text(Ps[0], 576*1.12, '576 chips = Groq Llama-2-70B inference deployment',
            fontsize=7.5, color='#555')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlabel('Model parameters (B)', fontsize=10)
    ax.set_ylabel('Minimum chips to fit one training step', fontsize=10)
    ax.set_title(f'Three levers that push the memory wall (batch {B/1e6:.0f}M tokens, T={T})',
                 fontsize=11)
    ax.legend(fontsize=7.5, loc='upper left', frameon=False)
    ax.grid(alpha=.3, which='both')
    plt.tight_layout()
    plt.savefig(os.path.join(FIGDIR, 'fig07_levers.png'), dpi=150)
    print("-> fig07_levers.png")

    # 表
    print()
    print("="*104)
    print("Table II · 三杠杆（所需芯片数；批 2M，T=2048）")
    print("="*104)
    print(f"{'参数量':>9}" + "".join(f"{n[:22]:>26s}" for n in names))
    print("-"*104)
    for i, c in enumerate(cfgs):
        line = f"{Ps[i]:>8.2f}B"
        for ys in curves:
            line += f"{ys[i]:>26,}"
        print(line)

    print()
    print("="*104)
    print("每个杠杆独立贡献（相对上一条线）")
    print("="*104)
    print(f"{'参数量':>9}{'微批':>10}{'再加LoRA':>11}{'再加int8':>11}{'总计':>10}")
    print("-"*104)
    for i in range(len(cfgs)):
        a, b, c_, d = (curves[j][i] for j in range(4))
        f = lambda x, y: "—" if y >= INF or x >= INF else f"{x/y:.1f}×"
        print(f"{Ps[i]:>8.2f}B{f(a,b):>10}{f(b,c_):>11}{f(c_,d):>11}{f(a,d):>10}")


if __name__ == "__main__":
    main()
