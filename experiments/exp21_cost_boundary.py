import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E14 · 成本归一化：把「576 颗」从边界的位置撤下来，换成钱
价格（SemiAnalysis 拆解，系统级）：
   LPU  ~$4,375/颗（$35,000/8 颗服务器）
   H100 ~$43,750/张（$350,000/8 卡 HGX）
"""
import modelcfg, resmodel, gpu

B, T = 2e6, 2048
LPU_USD, H100_USD = 4375, 43750
cfgs = modelcfg.configs()

PACK = [('Full+Adam', 'full_fp16', 'adam_fp32', 'none'),
        ('Full+ZeRO3', 'full_fp16', 'adam_fp32', 'zero3'),
        ('Full+ZeRO3+Adaf', 'full_fp16', 'adafactor', 'zero3'),
        ('LoRA+ZeRO3', 'lora16_fp16', 'adam_fp32', 'zero3'),
        ('LoRA+ZeRO3+int8', 'lora16_int8', 'adam_fp32', 'zero3')]

print("="*96)
print("① 同一个模型：LPU 与 H100 各要多少钱（系统级）")
print("="*96)
for p in [1.74, 6.74, 13.02, 32.53, 65.28]:
    c = min(cfgs, key=lambda x: abs(x['P']/1e9-p))
    print(f"\n模型 {c['P']/1e9:.2f}B")
    print(f"{'技术':<20}{'LPU 颗':>8}{'LPU $':>12}{'H100 张':>8}{'H100 $':>12}{'LPU/H100':>10}")
    for nm, mode, opt, shard in PACK:
        nl = resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard)
        ng = resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=gpu.GPU_HW)
        cl, cg = nl*LPU_USD, ng*H100_USD
        r = cl/cg if ng else 0
        print(f"{nm:<20}{nl:>8,}{cl:>12,}{ng:>8,}{cg:>12,}{r:>9.1f}×")

print()
print("="*96)
print("② 每块钱能买到什么（设计空间的两个坐标）")
print("="*96)
print(f"{'':<26}{'LPU':>16}{'H100':>16}{'比':>8}")
print(f"{'$/GB SRAM':<26}{LPU_USD/0.2307:>16,.0f}{H100_USD/80:>16,.0f}{H100_USD/80/(LPU_USD/0.2307):>8.2f}")
print(f"{'$/TFLOP bf16':<26}{LPU_USD/368:>16,.1f}{H100_USD/989:>16,.1f}{H100_USD/989/(LPU_USD/368):>8.2f}")
print(f"{'$/TFLOP(实测MFU 43%)':<26}{LPU_USD/368:>16,.1f}{H100_USD/(989*0.43):>16,.1f}{H100_USD/(989*0.43)/(LPU_USD/368):>8.2f}")
print(f"{'$/W':<26}{LPU_USD/400:>16,.1f}{H100_USD/700:>16,.1f}{H100_USD/700/(LPU_USD/400):>8.2f}")

print()
print("="*96)
print("③ 同预算下能训多大（$2.52M）")
print("="*96)
budget = 2_520_000
nl, ng = budget//LPU_USD, budget//H100_USD
print(f"  LPU {nl} 颗  |  H100 {ng} 张")
for nm, mode, opt, shard in PACK:
    ml = max([c['P']/1e9 for c in cfgs
              if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard) <= nl], default=0)
    mg = max([c['P']/1e9 for c in cfgs
              if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=gpu.GPU_HW) <= ng], default=0)
    print(f"  {nm:<20}{ml:>9.2f}B  |{mg:>9.2f}B")
