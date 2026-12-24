import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E1 · 相图：每个（模型规模 × 训练模式）格子，装下需要多少颗芯片
每格都对微批数做了优化（丙 的简化版），所以给的是"编译器排得最好时"的边界。
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import modelcfg, resmodel

B_TOKENS = 2e6
SEQ_LENS = [512, 2048, 8192, 32768]
MODES    = ['full_fp16', 'full_int8', 'lora16_fp16', 'lora16_int8']
LABEL    = {'full_fp16':'Full / bf16', 'full_int8':'Full / int8',
            'lora16_fp16':'LoRA r16 / bf16', 'lora16_int8':'LoRA r16 / int8'}


def min_chips(c, mode, T, B):
    """对微批数取最优，返回 (最小芯片数, 最优 m, 该点绑定约束)"""
    mmax = max(1, int(B // T))
    cands = sorted({max(1, min(mmax, x)) for x in
                    [1, 2, 4, 8, 16, 32, 64, 128, 256, 512] + [mmax]})
    best = None
    for m in cands:
        n = resmodel.chips_needed(c, mode, T, m, True, B)
        if best is None or n < best[0]:
            best = (n, m)
    n, m = best
    r = resmodel.resource(c, mode, n, B, T, m, True)
    return n, m, r['binding']


def main():
    cfgs = modelcfg.configs()
    Ps = np.array([c['P'] for c in cfgs])
    grid = np.zeros((len(MODES), len(cfgs), len(SEQ_LENS)))
    for ti, T in enumerate(SEQ_LENS):
        for mi, mode in enumerate(MODES):
            for ci, c in enumerate(cfgs):
                grid[mi, ci, ti] = min_chips(c, mode, T, B_TOKENS)[0]

    fig, axes = plt.subplots(1, 4, figsize=(16, 4.0))
    fig.subplots_adjust(wspace=0.12, left=0.115, right=0.895, top=0.72, bottom=0.26)
    for ti, (T, ax) in enumerate(zip(SEQ_LENS, axes)):
        raw = grid[:, :, ti].copy()
        infeasible = raw >= 1e8
        data = np.where(infeasible, np.nan, np.log10(np.maximum(raw, 1)))
        cmap = plt.cm.viridis.copy(); cmap.set_bad('#3a3a3a')
        img = ax.imshow(np.ma.masked_invalid(data), aspect='auto', cmap=cmap,
                        origin='lower', vmin=0, vmax=4)
        ax.set_xticks(range(len(cfgs)))
        ax.set_xticklabels([f"{p/1e9:.2g}" for p in Ps], rotation=60, fontsize=7)
        ax.set_title(f"T = {T}", fontsize=11)
        ax.set_xlabel("Parameters (B)", fontsize=8)
        ax.set_yticks(range(len(MODES)))
        if ti == 0:
            ax.set_yticklabels([LABEL[m] for m in MODES], fontsize=9)
        else:
            ax.tick_params(labelleft=False)
        # 只在 10 <= v <= 9999 的格子写数字，避免重叠
        for mi in range(len(MODES)):
            for ci in range(len(cfgs)):
                v = raw[mi, ci]
                if v >= 1e8:
                    ax.text(ci, mi, 'x', ha='center', va='center',
                            fontsize=8, color='#bbbbbb')
                elif 10 <= v < 10000:
                    ax.text(ci, mi, f"{v:,.0f}", ha='center', va='center',
                            fontsize=5.8,
                            color='white' if np.log10(v) < 2.3 else 'black')
        # 576 颗等值线（Groq 公开部署规模）
        if data.min() < np.log10(576) < data.max():
            ax.contour(data, levels=[np.log10(576)], colors='red',
                       linewidths=1.6, linestyles='--')
    cax = fig.add_axes([0.92, 0.28, 0.012, 0.45])
    fig.colorbar(img, cax=cax, label='log10(min chips)')

    fig.suptitle(f'Phase diagram: chips required to fit one training step '
                 f'(global batch {B_TOKENS/1e6:.0f}M tokens, microbatch optimized)\n'
                 f'red dashed contour = 576 chips, i.e. the chip count Groq uses '
                 f'to *serve* Llama-2-70B for inference',
                 fontsize=11, linespacing=1.5)
    plt.savefig(os.path.join(FIGDIR, 'fig06_phase.png'), dpi=150, bbox_inches='tight')
    print("-> fig06_phase.png")

    # 表格
    print()
    print("="*92)
    print(f"Table I · 最小芯片数（批 {B_TOKENS/1e6:.0f}M token，T=2048）")
    print("="*92)
    ti = SEQ_LENS.index(2048)
    print(f"{'参数量':>9}" + "".join(f"{LABEL[m]:>16s}" for m in MODES))
    print("-"*92)
    for ci, c in enumerate(cfgs):
        line = f"{c['P']/1e9:>8.2f}B"
        for mi in range(len(MODES)):
            line += f"{grid[mi,ci,ti]:>16,.0f}"
        print(line)

    # 边界：超过 576 颗（Groq 公开部署规模）就别想了
    print()
    print("="*92)
    print("边界：用 576 颗芯片（Groq 公开部署规模）最多能训多大？")
    print("="*92)
    for ti, T in enumerate(SEQ_LENS):
        out = []
        for mi, mode in enumerate(MODES):
            ok = [cfgs[ci]['P'] for ci in range(len(cfgs)) if grid[mi,ci,ti] <= 576]
            out.append(f"{LABEL[mode]}: {(max(ok)/1e9 if ok else 0):.2f}B")
        print(f"  T={T:>6}: " + " | ".join(out))

    np.save(os.path.join(FIGDIR, 'phase_grid.npy'), grid)
    return grid

if __name__ == "__main__":
    main()
