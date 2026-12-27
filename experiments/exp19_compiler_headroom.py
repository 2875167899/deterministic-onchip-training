import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E12 · 编译器能省多少：把 A / G / Buf 全压到零（上界）
       看 1024 颗粒能否把 6.74B 全参数装下，以及上限能推到哪
"""
import modelcfg, resmodel

B, T, N = 2e6, 2048, 1024
cfgs = modelcfg.configs()
c674 = [x for x in cfgs if abs(x['P']/1e9 - 6.74) < 0.01][0]

def hw(**kw):
    h = dict(resmodel.HW); h.update(kw); return h

def max_model(HW):
    return max([c['P']/1e9 for c in cfgs
                if resmodel.chips_needed(c, 'full_fp16', T, None, True, B, 8,
                                         'adam_fp32', 'none', hw=HW) <= N], default=0)

CASES = [
    ('baseline（现在）',                 {}),
    ('编译器消掉通信缓冲（Buf=0）',        dict(buf_mult=0)),
    ('+ 消掉激活（A=0）',                 dict(buf_mult=0, act_scale=0)),
    ('+ 消掉梯度（G=0，LOMO 式立即更新）',  dict(buf_mult=0, act_scale=0, g_scale=0)),
]
print("="*86)
print("E12 · 编译器上界：6.74B 全参数在 1024 颗上能不能装下？")
print("="*86)
for nm, kw in CASES:
    HW = hw(**kw)
    n = resmodel.chips_needed(c674, 'full_fp16', T, None, True, B, 8,
                              'adam_fp32', 'none', hw=HW)
    mx = max_model(HW)
    print(f"{nm:<32} 6.74B 需要 {n:>6} 颗   1024 颗上限 {mx:>6.2f}B")

print()
print("对照：6.74B 全参数 + ZeRO-3 在各种 Buf 假设下需要多少颗")
for bm in (2, 1, 0):
    HW = hw(buf_mult=bm)
    n = resmodel.chips_needed(c674, 'full_fp16', T, None, True, B, 8,
                              'adam_fp32', 'zero3', hw=HW)
    print(f"  buf_mult={bm}: {n} 颗")
