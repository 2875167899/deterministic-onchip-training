import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
E9 · 能耗模型（H6）
===============================================================================
E_step = N × P_chip × T_step
关键性质：算力受限时 T_step ∝ 1/N → 每步能耗与用多少芯片无关
          E_step = macs × (P_chip / mac_per_s)  → 只取决于「每 FLOP 能耗」

功耗口径：
   LPU   400 W/颗（系统级，SemiAnalysis：230 kW / 576 颗）
   H100  700 W（GPU TDP）；系统级 1250 W（10 kW / 8 卡）
"""
import modelcfg, resmodel, gpu

B, T = 2e6, 2048
cfgs = modelcfg.configs()
c674 = [x for x in cfgs if abs(x['P']/1e9 - 6.74) < 0.01][0]

def pj_per_mac(hw):
    return hw['power_w'] / hw['mac_per_s'] * 1e12   # pJ/MAC

print("="*92)
print("① 每 FLOP / 每 MAC 的能量（功耗 ÷ 算力）")
print("="*92)
for nm, hw in [('LPU（400W, 系统级）', resmodel.HW), ('H100（700W, TDP）', gpu.GPU_HW)]:
    pm = pj_per_mac(hw)
    print(f"  {nm:<24} {pm:6.2f} pJ/MAC = {pm/2:5.2f} pJ/FLOP")
h100_sys = dict(gpu.GPU_HW); h100_sys['power_w'] = gpu.GPU_HW['power_sys']
print(f"  {'H100（1250W, 系统级）':<24} {pj_per_mac(h100_sys):6.2f} pJ/MAC = {pj_per_mac(h100_sys)/2:5.2f} pJ/FLOP")
print()
print(f"  比值 LPU / H100(TDP)   = {pj_per_mac(resmodel.HW)/pj_per_mac(gpu.GPU_HW):.2f}×")
print(f"  比值 LPU / H100(系统)  = {pj_per_mac(resmodel.HW)/pj_per_mac(h100_sys):.2f}×")

print()
print("="*92)
print("② 每步能耗（6.74B，批 2M，ckpt=True）—— 与芯片数无关")
print("="*92)
print(f"{'技术组合':<24}{'MACs':>12}{'LPU kJ':>10}{'H100 kJ':>10}{'LPU/H100':>10}")
for nm, mode, opt, shard in [
        ('Full + Adam','full_fp16','adam_fp32','none'),
        ('LoRA','lora16_fp16','adam_fp32','none'),
        ('LoRA + ZeRO-3','lora16_fp16','adam_fp32','zero3')]:
    L,H,P = c674['L'], c674['H'], c674['P']
    f = resmodel.mode_f(c674, mode)
    r = 1.0            # ckpt=True
    macs = B * (P*(3+r) + 2*L*T*H*(1+r))
    e_l = macs * pj_per_mac(resmodel.HW) * 1e-12 / 1e3
    e_g = macs * pj_per_mac(gpu.GPU_HW) * 1e-12 / 1e3
    print(f"{nm:<24}{macs:>12.2e}{e_l:>10.1f}{e_g:>10.1f}{e_l/e_g:>10.2f}")

print()
print("="*92)
print("③ 每 token 能耗（6.74B, LoRA, 2M token/步）")
print("="*92)
L,H,P = c674['L'], c674['H'], c674['P']
macs = B * (P*4.0 + 2*L*T*H*2.0)
e_l = macs * pj_per_mac(resmodel.HW) * 1e-12
e_g = macs * pj_per_mac(gpu.GPU_HW) * 1e-12
print(f"  LPU : {e_l/B*1e3:.2f} J / 1e3 token  (每步 {e_l/1e3:.1f} kJ)")
print(f"  H100: {e_g/B*1e3:.2f} J / 1e3 token  (每步 {e_g/1e3:.1f} kJ)")
print(f"  比值: LPU/H100 = {e_l/e_g:.2f}×")

print()
print("="*92)
print("④ 敏感性：功耗假设变化时，结论是否翻转")
print("="*92)
print(f"{'H100 功耗':<16}{'LPU/H100 每FLOP能效比':>24}")
for p in [500, 600, 700, 900, 1250]:
    h = dict(gpu.GPU_HW); h['power_w'] = p
    print(f"  {p:>4} W{'':<10}{pj_per_mac(resmodel.HW)/pj_per_mac(h):>20.2f}×")
print("  （<1 表示 LPU 更省；>1 表示 H100 更省）")

print()
print("="*92)
print("⑤ 三种功耗口径下的每步能耗（6.74B LoRA, 2M token/步）")
print("="*92)
L,H,P = c674['L'], c674['H'], c674['P']
macs = B * (P*4.0 + 2*L*T*H*2.0)
print(f"{'方案':<30}{'功耗':>10}{'每步 kJ':>10}{'每1e3 token':>14}{'相对LPU':>9}")
rows = [
    ('LPU（系统级 400W/颗）', 400.0),
    ('H100（GPU TDP 700W）', 700.0),
    ('H100（系统级 1250W/卡）', 1250.0),
]
base = None
for nm, pw in rows:
    rate = resmodel.HW['mac_per_s'] if 'LPU' in nm else gpu.GPU_HW['mac_per_s']
    e = macs * (pw / rate)
    if base is None: base = e
    print(f"{nm:<30}{pw:>8.0f}W{e/1e3:>10.1f}{e/B*1e3:>14.2f}{e/base:>9.2f}")
print("  （假设 100% 利用率、不含网络/主机开销）")
