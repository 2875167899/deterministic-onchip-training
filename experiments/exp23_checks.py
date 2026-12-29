import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
import modelcfg, resmodel

B, T = 2e6, 2048
cfgs = modelcfg.configs()

print("Table VIII: largest trainable model (B) vs N")
stacks = [('Full+Adam', 'full_fp16', 'adam_fp32', 'none'),
          ('Full+ZeRO-3', 'full_fp16', 'adam_fp32', 'zero3'),
          ('Full+Z3+Adafactor', 'full_fp16', 'adafactor', 'zero3'),
          ('LoRA', 'lora16_fp16', 'adam_fp32', 'none'),
          ('LoRA+ZeRO-3', 'lora16_fp16', 'adam_fp32', 'zero3')]
print("{:<20}".format("stack") + "".join("{:>10}".format(f"N={N}") for N in [256,512,1024,2048]))
for nm, mode, opt, sh in stacks:
    row = []
    for N in [256,512,1024,2048]:
        mx = max([c['P']/1e9 for c in cfgs
                  if resmodel.chips_needed(c, mode, T, None, True, B, 8, opt, sh) <= N], default=0)
        row.append(mx)
    print("{:<20}".format(nm) + "".join("{:>10.2f}".format(x) for x in row))

# H2 ceiling ratio (8-bit Adam vs baseline), 1024 chips
b = max([c['P']/1e9 for c in cfgs if resmodel.chips_needed(c,'full_fp16',T,None,True,B,8,'adam_fp32','none') <= 1024], default=0)
a = max([c['P']/1e9 for c in cfgs if resmodel.chips_needed(c,'full_fp16',T,None,True,B,8,'adam_8bit','none') <= 1024], default=0)
print(f"\nH2 ceiling ratio: {a:.2f}/{b:.2f} = {a/b:.2f}x   (state ratio 16P/10P = 1.60)")

# recomputation overhead: 1.74B LoRA, layout (16,4,16), m=256 (paper V-F)
c1 = [x for x in cfgs if abs(x['P']/1e9-1.74) < 0.01][0]
r1 = resmodel.resource(c1,'lora16_fp16',1024,B,T,256,True,(16,4,16),8,'adam_fp32','none')
r0 = resmodel.resource(c1,'lora16_fp16',1024,B,T,256,False,(16,4,16),8,'adam_fp32','none')
print(f"recomputation overhead: {r1['T_step']*1e3:.1f} / {r0['T_step']*1e3:.1f} - 1 = {r1['T_step']/r0['T_step']-1:.1%}")

c = [x for x in cfgs if abs(x['P']/1e9-6.74) < 0.01][0]

# arithmetic intensity proxy: macs / (B*L*a_tok)
a_tok = resmodel.act_bytes_per_token(c, T)
r674 = resmodel.resource(c,'lora16_fp16',1024,B,T,488,True,(32,8,4),8,'adam_fp32','zero3')
ai = r674['macs']/(B*c['L']*a_tok)
print(f"AI proxy = {ai:.0f} MAC/byte   (a_tok={a_tok}, macs={r674['macs']:.3e})")
print(f"machine balance = {resmodel.HW['mac_per_s']/resmodel.HW['sram_bw']:.2f} MAC/byte")
