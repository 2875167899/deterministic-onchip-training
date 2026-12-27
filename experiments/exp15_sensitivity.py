import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E10 · 敏感性分析：所有 C 级假设逐项扫
===============================================================================
每行只改一个假设，其余保持基线：
  tp_max / 链路带宽 / 阵列利用率阈值 / 权重读次数 / 通信缓冲倍数 /
  ZeRO-3 all-gather 倍数 / reduce-scatter 系数 / 批大小 / 序列长
输出三个关键指标：
  ① 1024 颗下 Full+Adam 能训多大
  ② 1024 颗下 LoRA+ZeRO-3+int8 能训多大（天花板）
  ③ 6.74B LoRA 需要多少颗
  ④ 6.74B LoRA 在 1024 颗时的通信占比
"""
import modelcfg, resmodel

CF = modelcfg.configs()
C7 = [c for c in CF if abs(c['P']/1e9 - 6.74) < 0.01][0]

BASE = dict(tp_max=8, link=1.0, plane_dim=320, mem_reads=3,
            buf_mult=2, z3_mult=2, rs_half=0.5, B=2_000_000, T=2048)


def make_hw(ov):
    hw = dict(resmodel.HW)
    hw['plane_dim'] = ov['plane_dim']
    hw['link_bw'] = resmodel.HW['link_bw'] * ov['link']
    hw['mem_reads'] = ov['mem_reads']
    hw['buf_mult'] = ov['buf_mult']
    hw['z3_mult'] = ov['z3_mult']
    hw['rs_half'] = ov['rs_half']
    return hw


def evaluate(ov):
    hw = make_hw(ov)
    B, T, tp = ov['B'], ov['T'], ov['tp_max']
    mx_full = max([c['P'] for c in CF
                   if resmodel.chips_needed(c, 'full_fp16', T, None, True, B, tp,
                                            'adam_fp32', 'none', hw=hw) <= 1024], default=0) / 1e9
    mx_best = max([c['P'] for c in CF
                   if resmodel.chips_needed(c, 'lora16_int8', T, None, True, B, tp,
                                            'adam_fp32', 'zero3', hw=hw) <= 1024], default=0) / 1e9
    n_lora = resmodel.chips_needed(C7, 'lora16_fp16', T, None, True, B, tp,
                                   'adam_fp32', 'none', hw=hw)
    r = resmodel.best(C7, 'lora16_fp16', 1024, B, T, tp_max=tp,
                      optimizer='adam_fp32', shard='zero3', hw=hw)
    comm = (r['T_comm'] / r['T_step'] * 100) if r else float('nan')
    return mx_full, mx_best, n_lora, comm


VARIANTS = [
    ('基 线',              {}),
    ('TP_MAX = 4',        dict(tp_max=4)),
    ('TP_MAX = 16',       dict(tp_max=16)),
    ('链路 ×0.5',          dict(link=0.5)),
    ('链路 ×2',            dict(link=2.0)),
    ('利用率阈值 160',      dict(plane_dim=160)),
    ('利用率阈值 640',      dict(plane_dim=640)),
    ('权重读 2 次',        dict(mem_reads=2)),
    ('权重读 4 次',        dict(mem_reads=4)),
    ('缓冲 ×1',            dict(buf_mult=1)),
    ('缓冲 ×4',            dict(buf_mult=4)),
    ('ZeRO3 allgather ×1', dict(z3_mult=1)),
    ('ZeRO3 allgather ×4', dict(z3_mult=4)),
    ('reduce-scatter 不减半', dict(rs_half=1.0)),
    ('批 0.5M',            dict(B=500_000)),
    ('批 8M',              dict(B=8_000_000)),
    ('T = 512',            dict(T=512)),
    ('T = 8192',           dict(T=8192)),
]

print("="*100)
print("E10 · C 级假设敏感性（仅改一项）")
print("="*100)
print(f"{'变体':<22}{'Full+Adam 上限':>14}{'天花板':>10}{'6.74B LoRA 颗数':>16}{'通信占比':>10}")
print("-"*76)
base = None
for nm, ov in VARIANTS:
    o = dict(BASE); o.update(ov)
    f, b, n, cm = evaluate(o)
    if base is None: base = (f, b, n, cm)
    flag = ''
    if abs(f-base[0]) > 1e-9 or abs(b-base[1]) > 1e-9 or n != base[2]:
        flag = '  ← 变化'
    print(f"{nm:<22}{f:>13.2f}B{b:>9.2f}B{n:>16,}{cm:>9.1f}%{flag}")
