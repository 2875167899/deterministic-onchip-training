import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E8b · 归一化：不再用「同样芯片数」
===============================================================================
两边的物理底账（公开/第三方估算）：
  LPU  : GF 14nm，725 mm²，230 MB SRAM，~400 W/颗(系统级)，~$4,375/颗(系统级)
  H100 : TSMC 4N，814 mm²，80e9 晶体管，700 W(GPU TDP)，~$43,750/张(HGX)
来源：SemiAnalysis 拆解（经新智元转述）；NVIDIA 公开规格
"""
import modelcfg, resmodel, gpu

META = {
    'LPU':  dict(die=725, proc='GF 14nm', sram=220*1024**2, tf=368.0,
                 watt=400,  usd=4375,  trans=None),
    'H100': dict(die=814, proc='TSMC 4N',  sram=80e9,        tf=989.0,
                 watt=700,  usd=43750, trans=80e9),
}

def metrics(m):
    return dict(
        cap=m['sram'], comp=m['tf'], bw=None, die=m['die'],
        watt=m['watt'], usd=m['usd'],
    )

print("="*96)
print("① 物理底账")
print("="*96)
print(f"{'':<6}{'工艺':<12}{'die':>7}{'内存':>12}{'bf16算力':>12}{'功耗':>9}{'价格':>12}{'晶体管':>12}")
for k, m in META.items():
    tr = f"{m['trans']/1e9:.0f}B" if m['trans'] else "未公开"
    print(f"{k:<6}{m['proc']:<12}{m['die']:>6}mm²{m['sram']/1e9:>10.1f}GB"
          f"{m['tf']:>10.0f}TF{m['watt']:>7}W{m['usd']:>11,}${tr:>12}")

print()
print("="*96)
print("② 四种归一化下的比值（H100 / LPU，>1 表示 H100 占优）")
print("="*96)
print(f"{'指标':<12}{'每颗':>10}{'每mm²':>10}{'每瓦':>10}{'每美元':>10}")
print("-"*56)
l, h = META['LPU'], META['H100']
rows = [
    ('容量',      h['sram']/l['sram'],
                  h['sram']/h['die']/(l['sram']/l['die']),
                  h['sram']/h['watt']/(l['sram']/l['watt']),
                  h['sram']/h['usd']/(l['sram']/l['usd'])),
    ('算力',      h['tf']/l['tf'],
                  h['tf']/h['die']/(l['tf']/l['die']),
                  h['tf']/h['watt']/(l['tf']/l['watt']),
                  h['tf']/h['usd']/(l['tf']/l['usd'])),
    ('带宽',      3.35e12/ (55*2**40),
                  3.35e12/h['die']/((55*2**40)/l['die']),
                  3.35e12/h['watt']/((55*2**40)/l['watt']),
                  3.35e12/h['usd']/((55*2**40)/l['usd'])),
]
for nm, a, b, c, d in rows:
    print(f"{nm:<12}{a:>10.2f}{b:>10.2f}{c:>10.2f}{d:>10.2f}")

print()
print("="*96)
print("③ 同预算 / 同功耗 / 同面积下，各自能买多少颗")
print("="*96)
budget = 576 * 4375
print(f"  以 576 颗 LPU 的系统价 ${budget:,.0f} 为预算：")
print(f"    LPU  576 颗 | H100 {budget/43750:,.0f} 张")
print(f"  以 576 颗 LPU 的 230 kW 为功率预算：")
print(f"    LPU  576 颗 | H100 {230000/700:,.0f} 张（按 700W TDP）")
print(f"  以 576 颗 LPU 的 417,600 mm² 硅面积为面积预算：")
print(f"    LPU  576 颗 | H100 {576*725/814:,.0f} 张")

print()
print("="*96)
print("④ 同预算（$2.52M → H100 58 张）下，各自能训多大？")
print("="*96)
cfgs = modelcfg.configs(); B,T = 2e6, 2048
PACK = [('Full + Adam','full_fp16','adam_fp32','none'),
        ('Full + ZeRO-3','full_fp16','adam_fp32','zero3'),
        ('LoRA','lora16_fp16','adam_fp32','none'),
        ('LoRA + ZeRO-3','lora16_fp16','adam_fp32','zero3'),
        ('LoRA + ZeRO-3 + int8','lora16_int8','adam_fp32','zero3')]
NG = int(budget/43750)   # 57~58
print(f"  预算 = ${budget:,.0f}  →  LPU 576 颗，H100 {NG} 张")
print(f"{'技术组合':<24}{'LPU 最大':>12}{'H100 最大(表内)':>16}")
print("-"*54)
for nm, mode, opt, shard in PACK:
    ml = max([cc['P']/1e9 for cc in cfgs if resmodel.chips_needed(cc, mode, T, None, True, B, 8, opt, shard) <= 576], default=0)
    mg = max([cc['P']/1e9 for cc in cfgs if resmodel.chips_needed(cc, mode, T, None, True, B, 8, opt, shard, hw=gpu.GPU_HW) <= NG], default=0)
    print(f"{nm:<24}{ml:>11.2f}B{mg:>15.2f}B")
