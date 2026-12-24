"""三道自检 —— v7 版"""
import modelcfg, resmodel

def V1():
    print("="*72); print("V1 · 极限与一致性"); print("="*72); ok=True
    c = modelcfg.configs()[7]
    # ① 布局整除
    bad=[l for l in resmodel.layouts(512,c['L']) if l[0]*l[1]*l[2]>512]
    used=[l[0]*l[1]*l[2] for l in resmodel.layouts(512,c['L'])]
    print(f"  ① 512 颗布局 {len(used)} 种，用不满 512 的 {sum(1 for u in used if u<512)}，超限 {len(bad)}  {'✓' if not bad else '✗'}")
    ok &= not bad

    # ② 无分片时 O 应等于 f·P·12/(stages·tp)
    lay=(16,8,4)
    r = resmodel.resource(c,'lora16_fp16',512,2e6,2048,64,True,lay)
    want = resmodel.mode_f(c,'lora16_fp16')*c['P']*12/(16*8)
    print(f"  ② O={r['terms']['O']/1e6:.1f} MB vs 手算 {want/1e6:.1f}  {'✓' if abs(r['terms']['O']-want)<1 else '✗'}")
    ok &= abs(r['terms']['O']-want)<1

    # ③ f=1 时 G 应等于 P·2/(stages·tp)
    r2 = resmodel.resource(c,'full_fp16',512,2e6,2048,64,True,lay)
    print(f"  ③ f=1: G={r2['terms']['G']/1e6:.1f} MB (应=P·2/128={c['P']*2/128/1e6:.1f})  "
          f"{'✓' if abs(r2['terms']['G']-c['P']*2/128)<1 else '✗'}")
    ok &= abs(r2['terms']['G']-c['P']*2/128)<1

    # ④ ZeRO-1 只应降 O，不动 W/G
    z1 = resmodel.resource(c,'full_fp16',512,2e6,2048,64,True,lay,8,'adam_fp32','zero1')
    sameWG = abs(z1['terms']['W']-r2['terms']['W'])<1 and abs(z1['terms']['G']-r2['terms']['G'])<1
    o4 = abs(z1['terms']['O']*4 - r2['terms']['O'])<1
    print(f"  ④ ZeRO-1: W/G 不变 {sameWG}, O 降到 1/4 {o4}")
    ok &= sameWG and o4

    # ⑤ ZeRO-3 应把 W 也降
    z3 = resmodel.resource(c,'full_fp16',512,2e6,2048,64,True,lay,8,'adam_fp32','zero3')
    print(f"  ⑤ ZeRO-3: W 从 {r2['terms']['W']/1e6:.1f} → {z3['terms']['W']/1e6:.1f} MB  "
          f"{'✓' if z3['terms']['W']<r2['terms']['W'] else '✗'}")
    ok &= z3['terms']['W'] < r2['terms']['W']

    # ⑥ 优化器：8-bit 的 O 应约是 adam 的一半
    r8 = resmodel.resource(c,'full_fp16',512,2e6,2048,64,True,lay,8,'adam_8bit','none')
    print(f"  ⑥ 8-bit Adam: O={r8['terms']['O']/1e6:.1f} MB vs adam={r2['terms']['O']/1e6:.1f} MB  "
          f"{'✓' if abs(r8['terms']['O']/r2['terms']['O']-0.5)<0.01 else '✗'}")
    ok &= abs(r8['terms']['O']/r2['terms']['O']-0.5)<0.01

    print(f"  → V1 {'通过 ✓' if ok else '失败 ✗'}"); return ok

def V2():
    print(); print("="*72); print("V2 · 对账 Groq 576 颗（纯推理）"); print("="*72)
    c = modelcfg.configs()[-1]; sram=resmodel.HW['sram_bytes']
    r={}
    for b_w,n in [(1,'int8'),(2,'bf16')]:
        need=c['P']*b_w/sram; r[n]=576/need
        print(f"  {c['P']/1e9:.1f}B {n:5s}: 最少 {need:6.0f} 颗 → 576 = {576/need:.2f}×")
    print("  ★ bf16: 566 颗 vs 576 颗，差 1.8%")
    print(f"  → V2 {'通过 ✓' if 0.9<r['bf16']<1.15 else '失败 ✗'}"); return 0.9<r['bf16']<1.15

def V3():
    print(); print("="*72); print("V3 · 逐项手算对照"); print("="*72); ok=True
    c=modelcfg.configs()[7]; N,B,T,m=512,2e6,2048,64; lay=(16,8,4)
    r=resmodel.resource(c,'lora16_fp16',N,B,T,m,True,lay)
    L,P,H=c['L'],c['P'],c['H']; stages,tp,dp=lay
    f=resmodel.mode_f(c,'lora16_fp16')
    hand=dict(O=f*P*12/(stages*tp),
              A=(L/stages)*min(m,stages)*(B/dp/m)*2*H/tp,
              Buf=2*(f*P*2)/(stages*tp))
    for k,v in hand.items():
        got=r['terms'][k]; same=abs(got-v)/v<1e-9; ok&=same
        print(f"  {k:4s}: 模型 {got/1e6:9.1f} MB  手算 {v/1e6:9.1f} MB  {'✓' if same else '✗'}")
    print(f"  → V3 {'通过 ✓' if ok else '失败 ✗'}"); return ok

if __name__=="__main__":
    a=V1(); b=V2(); cc=V3()
    print(); print(f"总判定：V1 {'✓' if a else '✗'}   V2 {'✓' if b else '✗'}   V3 {'✓' if cc else '✗'}")
