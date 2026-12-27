import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E11 · 反解：给定「目标模型 P + 芯片数 N」，每颗芯片至少需要多少 SRAM？
        （给 co-design 用的设计约束表）
"""
import modelcfg, resmodel

B, T = 2e6, 2048
cfgs = modelcfg.configs()
TARGETS = [1.74, 6.74, 13.02, 32.53, 65.28]
PKGS = [('Full+Adam', 'full_fp16', 'adam_fp32', 'none'),
        ('Full+ZeRO3', 'full_fp16', 'adam_fp32', 'zero3'),
        ('Full+ZeRO3+Adafactor', 'full_fp16', 'adafactor', 'zero3'),
        ('LoRA+ZeRO3', 'lora16_fp16', 'adam_fp32', 'zero3'),
        ('LoRA+ZeRO3+int8', 'lora16_int8', 'adam_fp32', 'zero3')]
NS = [100, 1024]

def min_sram(c, mode, opt, shard, N):
    lo, hi = 1e6, 100e9
    # 若 hi 都不行则返回 None
    hw = dict(resmodel.HW); hw['sram_bytes'] = hi
    if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=hw) > N:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        hw = dict(resmodel.HW); hw['sram_bytes'] = mid
        if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=hw) <= N:
            hi = mid
        else:
            lo = mid
    return hi

print("="*104)
print("E11 · 每颗芯片所需的最小 SRAM（给定目标模型与芯片数）")
print("="*104)
for N in NS:
    print(f"\n--- N = {N} 颗 ---")
    print(f"{'目标':>8}{'技术组合':<26}{'每颗 SRAM':>14}{'总 SRAM':>12}")
    for p in TARGETS:
        c = min(cfgs, key=lambda x: abs(x['P']/1e9 - p))
        for nm, mode, opt, shard in PKGS:
            s = min_sram(c, mode, opt, shard, N)
            if s is None:
                print(f"{p:>7.2f}B{nm:<26}{'不可行':>14}")
            else:
                print(f"{p:>7.2f}B{nm:<26}{s/1e6:>12.1f}MB{N*s/1e9:>11.1f}GB")
