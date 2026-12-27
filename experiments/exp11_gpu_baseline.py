import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E8 · GPU 基线（H100）对照
===============================================================================
同一套资源模型、同一套省内存技术、同一批大小(B=2M)、同一序列长(T=2048)。
GPU 规格：H100 SXM5 80GB —— 80e9 B HBM3 / 3.35 TB/s / 989 TFLOPS bf16 / NVLink 900 GB/s
"""
import modelcfg, resmodel, gpu

B, T = 2e6, 2048
cfgs = modelcfg.configs()
LPU, GPU = resmodel.HW, gpu.GPU_HW
INF = 10**9

PACKAGES = [
    ('Full + Adam',          'full_fp16',   'adam_fp32', 'none'),
    ('Full + ZeRO-3',        'full_fp16',   'adam_fp32', 'zero3'),
    ('LoRA r16',             'lora16_fp16', 'adam_fp32', 'none'),
    ('LoRA + ZeRO-3',        'lora16_fp16', 'adam_fp32', 'zero3'),
    ('LoRA + ZeRO-3 + int8', 'lora16_int8', 'adam_fp32', 'zero3'),
]

def chips(c, mode, opt, shard, hw):
    return resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=hw)

c674 = [x for x in cfgs if abs(x['P']/1e9 - 6.74) < 0.01][0]

print("="*92)
print("① 每颗芯片 / 每张卡规格")
print("="*92)
for nm, h in [('LPU (TSP)', LPU), ('H100 SXM5', GPU)]:
    print(f"  {nm:<12} 容量 {h['sram_bytes']/1e9:7.1f} GB   "
          f"算力 {h['mac_per_s']*2/1e12:7.1f} TFLOPS bf16   "
          f"带宽 {h['sram_bw']/1e12:6.2f} TB/s")

print()
print("="*92)
print("② 训练 6.74B 模型：各技术组合所需的芯片数")
print("="*92)
print(f"{'技术组合':<26}{'LPU':>12}{'H100':>12}{'倍数':>10}")
print("-"*62)
for nm, mode, opt, shard in PACKAGES:
    nl = chips(c674, mode, opt, shard, LPU)
    ng = chips(c674, mode, opt, shard, GPU)
    print(f"{nm:<26}{('不可行' if nl>=INF else f'{nl:,}'):>12}{ng:>12,}"
          f"{('—' if nl>=INF else f'{nl/ng:.0f}×'):>10}")

print()
print("="*92)
print("③ 1024 颗/张 芯片下的最大可训模型（表内 0.08–65B）")
print("="*92)
print(f"{'技术组合':<26}{'LPU 最大':>14}{'H100 最大':>14}")
print("-"*56)
for nm, mode, opt, shard in PACKAGES:
    mxl = max([cc['P']/1e9 for cc in cfgs if chips(cc, mode, opt, shard, LPU) <= 1024], default=0)
    mxg = max([cc['P']/1e9 for cc in cfgs if chips(cc, mode, opt, shard, GPU) <= 1024], default=0)
    print(f"{nm:<26}{f'{mxl:.2f}B':>14}{f'{mxg:.2f}B':>14}"
          + ("  ← GPU 全表都装得下" if mxg >= 65 else ""))

print()
print("="*92)
print("④ 同样 1024 颗/张，训练同一个 6.74B 模型的单步时间")
print("="*92)
print(f"{'技术组合':<26}{'LPU (ms)':>12}{'H100 (ms)':>12}{'倍数':>10}")
print("-"*62)
for nm, mode, opt, shard in PACKAGES:
    rl = resmodel.best(c674, mode, 1024, B, T, optimizer=opt, shard=shard, hw=LPU)
    rg = resmodel.best(c674, mode, 1024, B, T, optimizer=opt, shard=shard, hw=GPU)
    if rl is None or rg is None:
        print(f"{nm:<26}{'—':>12}{'—':>12}{'—':>10}")
        continue
    print(f"{nm:<26}{rl['T_step']*1e3:>12.1f}{rg['T_step']*1e3:>12.1f}"
          f"{rl['T_step']/rg['T_step']:>9.1f}×")
