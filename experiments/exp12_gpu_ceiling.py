import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""GPU 在 576 张时的真实上限（用架构族放大，不限于 65B 表）"""
import modelcfg, resmodel, gpu
B, T = 2e6, 2048

def P_of(L, H, Hp): return modelcfg.param_count(L, H, Hp)

for nm, shard, mode, opt in [("Full + ZeRO-3","zero3","full_fp16","adam_fp32"),
                             ("LoRA + ZeRO-3","zero3","lora16_fp16","adam_fp32")]:
    print(f"\n== {nm} ==")
    for H in [8192, 16384, 24576]:
        Hp = int(H*2.6875)
        lo, hi = 20, 2000
        for _ in range(30):
            mid = (lo+hi)//2
            c = dict(P=P_of(mid,H,Hp), L=mid, H=H, Hp=Hp, N=64, vocab=32000)
            n = resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, shard, hw=gpu.GPU_HW)
            if n <= 576: lo = mid
            else: hi = mid
        L = lo
        c = dict(P=P_of(L,H,Hp), L=L, H=H, Hp=Hp, N=64, vocab=32000)
        print(f"  H={H:>6} → 最多 L={L:>4}, P ≈ {c['P']/1e9:7.1f}B")
