import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E5 · 技术交互：A+B 是不是等于 A 的收益 × B 的收益？
固定模型 6.74B、1024 颗芯片、批 2M、T=2048、m=488，布局固定为基线的最省内存布局
"""
import modelcfg, resmodel

B, T, N, M = 2e6, 2048, 1024, 488
c = modelcfg.configs()[7]


def mem(mode='full_fp16', opt='adam_fp32', shard='none', lay=None):
    if lay is None:
        lay = min(resmodel.layouts(N, c['L'], 8),
                  key=lambda l: resmodel.resource(
                      c, mode, N, B, T, M, True, l, 8, opt, shard)['mem_total'])
    return resmodel.resource(c, mode, N, B, T, M, True, lay, 8, opt, shard)


# 固定布局：基线最省内存的那个
base_lay = min(resmodel.layouts(N, c['L'], 8),
               key=lambda l: mem(lay=l)['mem_total'])
print(f"固定布局 = {base_lay}  (stages,tp,dp)")
print()
M0 = mem(lay=base_lay)['mem_total']
print(f"基线内存: {M0/1e6:.0f} MB")
print()

# 单技术与两两组合
TECH = {
    'LoRA':      dict(mode='lora16_fp16', opt='adam_fp32', shard='none'),
    'ZeRO-1':    dict(mode='full_fp16', opt='adam_fp32', shard='zero1'),
    'ZeRO-2':    dict(mode='full_fp16', opt='adam_fp32', shard='zero2'),
    'ZeRO-3':    dict(mode='full_fp16', opt='adam_fp32', shard='zero3'),
    'Adafactor': dict(mode='full_fp16', opt='adafactor', shard='none'),
    'int8':      dict(mode='full_int8', opt='adam_fp32', shard='none'),
}

print("="*92)
print("单技术的内存缩减倍数（相对基线）")
print("="*92)
single = {}
for k, kw in TECH.items():
    r = mem(lay=base_lay, **kw)
    single[k] = M0 / r['mem_total']
    print(f"  {k:<12}{r['mem_total']/1e6:>8.0f} MB    缩减 {single[k]:>6.2f}×")

print()
print("="*92)
print("两两组合：实测 vs 「相乘」预测")
print("="*92)
print(f"{'组合':<22}{'实测MB':>9}{'实测倍数':>9}{'相乘预测':>10}{'实际/预测':>10}")
print("-"*70)
import itertools
for a, b in itertools.combinations(TECH, 2):
    kw = dict(TECH[a])
    # 合并：shard 取更高级别，mode/opt 若冲突则跳过
    kw2 = dict(TECH[b])
    if kw['mode'] != kw2['mode'] and 'full_fp16' != kw['mode'] and 'full_fp16' != kw2['mode']:
        continue
    merged = dict(mode='full_fp16', opt='adam_fp32', shard='none')
    for t in (a, b):
        if 'lora' in TECH[t]['mode']: merged['mode'] = 'lora16_fp16'
        if TECH[t]['shard'] != 'none':
            # 取更高级别
            order = ['none','zero1','zero2','zero3']
            if order.index(TECH[t]['shard']) > order.index(merged['shard']):
                merged['shard'] = TECH[t]['shard']
        if TECH[t]['opt'] != 'adam_fp32': merged['opt'] = TECH[t]['opt']
        if 'int8' in TECH[t]['mode']: merged['mode'] = 'full_int8' if merged['mode']=='full_fp16' else 'lora16_int8'
    r = mem(lay=base_lay, **merged)
    actual = M0 / r['mem_total']
    pred = single[a] * single[b]
    print(f"  {a+' + '+b:<20}{r['mem_total']/1e6:>9.0f}{actual:>9.2f}×{pred:>10.2f}×{actual/pred:>10.2f}")
