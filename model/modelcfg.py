"""
架构参数 → 参数量
公式：P = L·(4H² + 3·H·H′) + 2·V·H
      └ 注意力 Q/K/V/O 4H² ┘ └ 门控 FFN gate/up/down 3HH′ ┘ └ 词嵌入 ┘
经 LLaMA-7B / 13B 校验（误差 <4%）

注意：横轴用**实算参数量**，不用标称型号名。这样避免"7B 模型其实是 6.7B"的口径混乱。
"""

VOCAB = 32000

# (L, 隐藏维 H, FFN 中间维 H', 头数 N)  —— 一组覆盖 4 个数量级的稠密 Transformer
ARCHS = [
    (12,  512,  2048,  8),
    (12,  768,  3072, 12),
    (24,  768,  3072, 12),
    (24, 1024,  4096, 16),
    (24, 1536,  6144, 16),
    (24, 2048,  8192, 16),
    (28, 2560, 10240, 20),
    (32, 4096, 11008, 32),
    (40, 5120, 13824, 40),
    (60, 6656, 17920, 52),
    (80, 8192, 22016, 64),
]

def param_count(L, H, Hp, vocab=VOCAB):
    per_layer = 4*H*H + 3*H*Hp
    return L*per_layer + 2*vocab*H

def configs():
    """返回按参数量排序的架构列表"""
    out = []
    for (L, H, Hp, N) in ARCHS:
        P = param_count(L, H, Hp)
        out.append(dict(P=P, L=L, H=H, Hp=Hp, N=N, vocab=VOCAB))
    return sorted(out, key=lambda c: c['P'])

if __name__ == "__main__":
    hq = "H'"
    print(f"{'参数量':>10}{'L':>5}{'H':>6}{hq:>8}{'N':>4}{hq+'/H':>7}")
    print("-"*44)
    for c in configs():
        print(f"{c['P']/1e9:>9.2f}B{c['L']:>5}{c['H']:>6}{c['Hp']:>8}{c['N']:>4}{c['Hp']/c['H']:>7.2f}")
    print()
    # 校验 LLaMA-7B / 13B
    for (L,H,Hp,N),name in [((32,4096,11008,32),'LLaMA-7B'), ((40,5120,13824,40),'LLaMA-13B')]:
        print(f"  校验 {name:10s}: {param_count(L,H,Hp)/1e9:.2f}B")


def lora_params(c, r=16):
    """
    LoRA 可训练参数量（rank r）
      注意力 4 个 HxH 矩阵，每个加 A(r×H)+B(H×r) → 8rH
      FFN    gate/up (H×H') + down (H'×H)，每个加 r(H+H') → 3r(H+H')
    每层 = 11rH + 3rH' = r(11H + 3H')
    """
    per_layer = r * (11*c['H'] + 3*c['Hp'])
    return c['L'] * per_layer

def lora_fraction(c, r=16):
    return lora_params(c, r) / c['P']


def prefix_params(c, prefix_len=10):
    """Prefix tuning: 每层加 K/V 各 prefix_len×H 个参数 → 2·L·H·p"""
    return 2 * c['L'] * c['H'] * prefix_len

def adapter_params(c, bottleneck=64):
    """Houlsby 式 adapter（注意力后 + FFN 后各一个）：每层 4·H·d → L·4·H·d"""
    return 4 * c['L'] * c['H'] * bottleneck

def bitfit_params(c):
    """BitFit 只训 bias。LLaMA 类架构线性层无 bias → 近似 0。
    参考：RoBERTa-base 实测 0.55%，但那是有 bias 的 BERT 系。"""
    return 0
