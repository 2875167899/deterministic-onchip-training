import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E5b · 用「按项分解」模型检验交互：比「整体相乘」更准吗？
假设：每个技术只降自己那一项，组合时逐项相乘再求和。
"""
import itertools, modelcfg, resmodel

B, T, N, M = 2e6, 2048, 1024, 488
c = modelcfg.configs()[7]
KEYS = ['W', 'G', 'O', 'A', 'Buf']

base_lay = min(resmodel.layouts(N, c['L'], 8),
               key=lambda l: resmodel.resource(c, 'full_fp16', N, B, T, M,
                                               True, l, 8, 'adam_fp32', 'none')['mem_total'])

def terms(mode='full_fp16', opt='adam_fp32', shard='none'):
    return resmodel.resource(c, mode, N, B, T, M, True, base_lay, 8, opt, shard)['terms']

base = terms()
TECH = {
    'LoRA': ('lora16_fp16', 'adam_fp32', 'none'),
    'ZeRO-1': ('full_fp16', 'adam_fp32', 'zero1'),
    'ZeRO-2': ('full_fp16', 'adam_fp32', 'zero2'),
    'ZeRO-3': ('full_fp16', 'adam_fp32', 'zero3'),
    'Adafactor': ('full_fp16', 'adafactor', 'none'),
    'int8': ('full_int8', 'adam_fp32', 'none'),
}

# 每个技术对各单项的缩减因子
ratio = {k: {t: (terms(*v)[t] / base[t] if base[t] else 1.0) for t in KEYS}
         for k, v in TECH.items()}

print("="*80)
print("单技术对各单项的缩减因子（1 = 没影响）")
print("="*80)
print(f"{'技术':<12}" + "".join(f"{t:>8}" for t in KEYS))
for k in TECH:
    print(f"{k:<12}" + "".join(f"{ratio[k][t]:>8.2f}" for t in KEYS))

print()
print("="*80)
print("组合：整体相乘预测 vs 按项分解预测（哪个更准？）")
print("="*80)
print(f"{'组合':<20}{'实测':>9}{'整体相乘':>10}{'按项分解':>10}{'误差(项)':>10}")
print("-"*62)

def merge(a, b):
    order = ['none','zero1','zero2','zero3']
    mode='full_fp16'; opt='adam_fp32'; sh='none'
    for k in (a,b):
        m,o,s = TECH[k]
        if 'lora' in m: mode = 'lora16_fp16'
        if 'int8' in m: mode = 'lora16_int8' if mode=='lora16_fp16' else 'full_int8'
        if o != 'adam_fp32': opt = o
        if order.index(s) > order.index(sh): sh = s
    return mode, opt, sh

import itertools
err_prod, err_term = [], []
for a,b in itertools.combinations(TECH,2):
    m,o,s = merge(a,b)
    actual = sum(terms(m,o,s).values())
    # 整体相乘
    pred_prod = (sum(terms(*TECH[a]).values())/sum(base.values())) * \
                (sum(terms(*TECH[b]).values())/sum(base.values())) * sum(base.values())
    # 按项分解
    pred_term = sum(base[t] * ratio[a][t] * ratio[b][t] for t in KEYS)
    err_prod.append(abs(pred_prod-actual)/actual)
    err_term.append(abs(pred_term-actual)/actual)
    print(f"{a+' + '+b:<20}{actual/1e6:>9.0f}{pred_prod/1e6:>10.0f}"
          f"{pred_term/1e6:>10.0f}{abs(pred_term-actual)/actual*100:>9.1f}%")

print()
print(f"平均相对误差：整体相乘 {sum(err_prod)/len(err_prod)*100:.1f}%   "
      f"按项分解 {sum(err_term)/len(err_term)*100:.1f}%")
