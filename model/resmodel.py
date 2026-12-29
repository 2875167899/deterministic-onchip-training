"""
三条约束 + 三种并行 + 省内存技术旋钮  (v7)
==========================================
内存预算分解：
    M = W + G + O + A + Buf
    W   权重(计算副本)   P·b_w        / (stages·tp) / shard_w
    G   梯度            f·P·b_g      / (stages·tp) / shard_g
    O   优化器状态       f·P·b_o      / (stages·tp) / shard_o
    A   激活            (L/stages)·inflight·S·act_ptok / tp
    Buf 通信缓冲

旋钮（v7 新增）：
    optimizer ∈ {adam_fp32, adam_8bit, adafactor, sgd}   → 换 b_o
    shard     ∈ {none, zero1, zero2, zero3}               → 换分片因子
"""
import modelcfg, math

HW = dict(
    macc=409_600, freq=0.9e9, sram_bytes=220*1024*1024, sram_bw=55*2**40,
    plane_dim=320, links_per_chip=4, link_bytes=320,
    # 官方公开规格：750 TOPS INT8 / 188 TFLOPS FP16 @ 900 MHz。
    # 本文按 FP16 计：188 TFLOPS = 94e12 MAC/s。
    mac_per_s=94e12,
    power_w=400.0,   # 系统级功耗/芯片（SemiAnalysis 拆解估算）
    # 片间链路带宽（每芯片）：4 条 × 320 B/cycle × 0.9 GHz
    link_bw=4*320*0.9e9,
)
CYCLES_PER_S = HW['freq']

# 训练模式：只保留 f 与权重字节；优化器/分片由新参数控制
MODES = {
    'full_fp16'    : dict(b_w=2, rank=0,  label='Full bf16'),
    'full_int8'    : dict(b_w=1, rank=0,  label='Full int8'),
    'lora16_fp16'  : dict(b_w=2, rank=16, label='LoRA r16 bf16'),
    'lora16_int8'  : dict(b_w=1, rank=16, label='LoRA r16 int8'),
    'bitfit_fp16'  : dict(b_w=2, rank=-1, label='BitFit bf16'),
    'prefix_fp16'  : dict(b_w=2, rank=-2, label='Prefix bf16'),
    'adapter_fp16' : dict(b_w=2, rank=-3, label='Adapter bf16'),
    # v7.4 补全: 低秩/低位数档
    'lora8_fp16'   : dict(b_w=2, rank=8,  label='LoRA r8 bf16'),
    'lora32_fp16'  : dict(b_w=2, rank=32, label='LoRA r32 bf16'),
    'full_int4'    : dict(b_w=0.5, rank=0,  label='Full int4'),
    'lora16_int4'  : dict(b_w=0.5, rank=16, label='LoRA r16 int4'),
}

TP_MAX = 8

# ---- 优化器：每可训练参数的优化器状态字节 ----
# 16P 里 12P 是 adam fp32（主副本4 + m4 + v4）
OPTIMIZERS = {
    'adam_fp32' : dict(b_o=12, label='Adam (fp32 states)'),
    'adam_8bit' : dict(b_o=6,  label='8-bit Adam'),
    'adafactor' : dict(b_o=4,  label='Adafactor'),
    'sgd'       : dict(b_o=4,  label='SGD (no momentum)'),  # v7.1 修：原来 label 写 momentum 但 b_o 只算主副本
}
B_GRAD = 2   # 梯度按 bf16

# ---- ZeRO 分片：被分片的项（除以 dp） ----
SHARD = {
    'none'  : dict(w=1, g=1, o=1, label='No sharding'),
    'zero1' : dict(w=1, g=1, o=1, label='ZeRO-1 (optimizer)'),
    'zero2' : dict(w=1, g=1, o=1, label='ZeRO-2 (+gradients)'),
    'zero3' : dict(w=1, g=1, o=1, label='ZeRO-3 (+params)'),
}


def mode_f(c, mode):
    r = MODES[mode]['rank']
    if r == 0:   return 1.0
    if r > 0:    return modelcfg.lora_fraction(c, r)
    # v7.1：不再用编的常数，改为按超参算
    # 参考 PEFT 综述 arXiv:2312.12148 表 III/VI 的实测比例
    if r == -1:  return modelcfg.bitfit_params(c) / c['P']    # BitFit（LLaMA 无 bias ≈ 0）
    if r == -2:  return modelcfg.prefix_params(c, prefix_len=10) / c['P']
    if r == -3:  return modelcfg.adapter_params(c, bottleneck=64) / c['P']
    return 1.0


def layouts(N, L, tp_max=TP_MAX):
    """
    枚举合法布局，允许**用不满 N 颗**（工程现实：有些芯片可以空着）。
    v7.1 修正：原版要求 stages·tp·dp == N，导致 N 增大反而可行布局变少
    （若不这样，N 变大反而可能排不出布局，出现非单调的假象）。
    现在：对每个 (stages, tp) 取 dp = floor(N/(stages·tp))。
    """
    out = []
    for stages in range(1, min(N, L) + 1):
        for tp in range(1, min(tp_max, N // stages) + 1):
            dp = N // (stages * tp)
            if dp >= 1:
                out.append((stages, tp, dp))
    return out or [(1, 1, N)]


def act_bytes_per_token(c, T):
    return 20*c['H'] + 6*c['Hp'] + 2*T*c['N']


def resource(c, mode, N, B_tokens, T, m, ckpt=True, layout=None,
             tp_max=TP_MAX, optimizer='adam_fp32', shard='none',
             vocab_chunked=True, hw=None):
    if hw is None:
        hw = HW
    L, P, H = c['L'], c['P'], c['H']
    f, b_w = mode_f(c, mode), MODES[mode]['b_w']
    m = max(1, min(m, int(B_tokens // T))) if T > 0 else m

    if layout is None:
        layout = layouts(N, L, tp_max)[0]
    stages, tp, dp = layout

    base = dict(fits=False, binding='INVALID', layout=layout, stages=stages,
                tp=tp, dp=dp, mem_ratio=9e9, T_step=9e9, T_compute=9e9,
                T_comm=9e9, T_mem=9e9, terms={}, bubble=0, util=0, macs=0,
                attn_share=0, optimizer=optimizer, shard=shard)
    if stages*tp*dp > N or stages > min(N, L) or tp > tp_max:
        return base

    tok_rep  = B_tokens / dp
    S        = tok_rep / m
    inflight = min(m, stages)
    util     = min(1.0, S / hw['plane_dim'])
    bubble   = (stages - 1) / (m + stages - 1) if m > 0 else 0.0

    # ---- 分片因子：哪些项被 dp 除以 ----
    sw = dp if shard == 'zero3' else 1
    sg = dp if shard in ('zero2', 'zero3') else 1
    so = dp if shard in ('zero1', 'zero2', 'zero3') else 1
    per = stages * tp
    chips_used = stages * tp * dp

    b_o = OPTIMIZERS[optimizer]['b_o']

    # ---- C1 容量 ----
    W = P * b_w / per / sw
    G = f * P * B_GRAD / per / sg * hw.get('g_scale', 1.0)
    O = f * P * b_o / per / so
    act_ptok = (2*H if ckpt else act_bytes_per_token(c, T)) / tp
    A = (L/stages) * inflight * S * act_ptok * hw.get('act_scale', 1.0)
    # v7.1 补：Survey Table 18 第 ⑩ 项 —— 最后一层的 logits softmax  4·B·T·V
    #   · 只在最后一层/最后一阶段出现
    #   · vocab_chunked=True（默认，对应 fused/chunked cross-entropy）时不物化
    #   · ckpt=True（重算）时也不需要保存（会重算出来）
    if (not ckpt) and (not vocab_chunked):
        A += inflight * S * 4 * c['vocab'] / tp
    Buf = hw.get('buf_mult', 2) * (f * P * B_GRAD) / per / sg
    mem = W + G + O + A + Buf
    fits = mem <= hw['sram_bytes']

    # ---- C2 算力 ----
    r = 1 if ckpt else 0
    macs = B_tokens * (P * (3+r) + 2 * L * T * H * (1+r))
    T_compute = macs / (chips_used * hw['mac_per_s'] * hw.get('mfu', 1.0)) / util / (1 - bubble)

    # ---- C3 通信 ----
    bw = hw['link_bw']
    tp_bytes = (L/stages) * 4 * (tp-1)/tp * tok_rep * H * 2
    pp_bytes = tok_rep * H * 2 * (stages-1) / tp
    # DP 梯度同步：ZeRO-1 同 DP；ZeRO-2/3 变 reduce-scatter（量减半）
    dp_bytes = 2 * (dp-1)/dp * (f * P * B_GRAD) / per
    if shard in ('zero2', 'zero3'):
        dp_bytes *= hw.get('rs_half', 0.5)
    # ZeRO-3：每层前向/反向都要 all-gather 参数（每卡只拿自己那份之外的部分）
    zero3_bytes = 0.0
    if shard == 'zero3':
        zero3_bytes = hw.get('z3_mult', 2) * (P * b_w / per) * (dp-1)/dp
    T_comm = (tp_bytes + pp_bytes + dp_bytes + zero3_bytes) / bw

    # ---- C4 片内带宽 ----
    T_mem = hw.get('mem_reads', 3) * P * b_w / chips_used / hw['sram_bw']

    T_step = max(T_compute, T_comm, T_mem)
    binding = ('compute' if T_step == T_compute else
               'comm' if T_step == T_comm else 'sram_bw')

    return dict(fits=fits, binding=binding if fits else 'INFEASIBLE',
                T_step=T_step, T_compute=T_compute, T_comm=T_comm, T_mem=T_mem,
                mem_total=mem, mem_ratio=mem/hw['sram_bytes'],
                terms=dict(W=W, G=G, O=O, A=A, Buf=Buf),
                stages=stages, tp=tp, dp=dp, bubble=bubble, util=util,
                vocab_chunked=vocab_chunked,
                macs=macs, optimizer=optimizer, shard=shard,
                comm=dict(tp=tp_bytes, pp=pp_bytes, dp=dp_bytes, zero3=zero3_bytes))


def best(c, mode, N, B, T, ckpt=True, tp_max=TP_MAX,
         optimizer='adam_fp32', shard='none',
         ms=(8,16,32,64,128,256,488,976), hw=None):
    bestv = None
    for lay in layouts(N, c['L'], tp_max):
        for m in ms:
            r = resource(c, mode, N, B, T, m, ckpt, lay, tp_max, optimizer, shard, hw=hw)
            if not r['fits']: continue
            if bestv is None or r['T_step'] < bestv['T_step']: bestv = r
    return bestv


def chips_needed(c, mode, T, m=None, ckpt=True, B=1e6, tp_max=TP_MAX,
                 optimizer='adam_fp32', shard='none',
                 m_list=(8,16,32,64,128,256,488,976), hw=None):
    if hw is None:
        hw = HW
    """解析求最小芯片数（不能用二分：可行性对 N 不单调）"""
    L, P, H = c['L'], c['P'], c['H']
    f, b_w = mode_f(c, mode), MODES[mode]['b_w']
    sr = hw['sram_bytes']
    ms = [m] if m is not None else list(m_list)
    mmax = max(1, int(B // T)) if T > 0 else 10**9
    ms = sorted({max(1, min(mmax, x)) for x in ms})
    act_ptok = (2*H if ckpt else act_bytes_per_token(c, T))

    best_n = None
    for stages in range(1, L + 1):
        for tp in range(1, min(tp_max, 4096) + 1):
            per = stages*tp
            for m in ms:
                inflight = min(m, stages)
                C = (L/stages) * inflight * (B/m) * act_ptok / tp * hw.get('act_scale', 1.0)
                for dp in [1]:
                    # 分片因子依赖 dp；这里需要解一个不等式
                    # 对 shard=none：与 dp 无关，直接解
                    fixed = (P*b_w + f*P*B_GRAD*hw.get('g_scale', 1.0)
                             + f*P*OPTIMIZERS[optimizer]['b_o']
                             + hw.get('buf_mult', 2)*f*P*B_GRAD*hw.get('g_scale', 1.0)) / per
                    remain = sr - fixed
                    if remain <= 0: continue
                    d = max(1, math.ceil(C / remain))
                    N = per * d
                    if best_n is None or N < best_n: best_n = N
                # 有分片的：逐级枚举 dp（ZeRO 下固定项也会被分片）
                if shard != 'none':
                    for dp in _candidate_dps(sr, per, P, b_w, f, optimizer, shard, C,
                                             buf=hw.get('buf_mult', 2)):
                        N = per * dp
                        if best_n is None or N < best_n: best_n = N
    return best_n if best_n is not None else 10**9


def _candidate_dps(sr, per, P, b_w, f, optimizer, shard, C, limit=10**5, buf=2):
    """ZERO 分片下求最小 dp：直接扫描（dp 从 1 到 limit，提前剪枝）"""
    b_o = OPTIMIZERS[optimizer]['b_o']
    out = []
    dp = 1
    while dp <= limit:
        sw = dp if shard == 'zero3' else 1
        sg = dp if shard in ('zero2', 'zero3') else 1
        so = dp if shard in ('zero1', 'zero2', 'zero3') else 1
        fixed = (P*b_w/sw + f*P*B_GRAD/sg + f*P*b_o/so + buf*f*P*B_GRAD/sg) / per
        act = C / dp
        if fixed + act <= sr:
            out.append(dp); break
        dp = dp * 2 if dp < 64 else dp + max(1, dp//8)
    return out
