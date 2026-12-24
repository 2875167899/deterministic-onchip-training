"""
GPU 基线（H100 SXM5 80GB，公开规格）
==========================================================================
仅用于与 LPU 在同一套资源模型、同一套省内存技术下比较。
口径（必须写明）：
  · HBM 容量 80 GB（80e9 B）
  · HBM 带宽 3.35 TB/s
  · BF16 dense 989 TFLOPS → 494.5e12 MAC/s
  · NVLink 4：900 GB/s（按整卡计）
  · 利用率按 100% 峰值（对 GPU 偏乐观）
  · 不含 L2、不含 kernel 启动开销、不含框架开销
"""
GPU_HW = dict(
    freq=0.9e9,                       # 占位（时间计算已用绝对速率，不依赖它）
    mac_per_s=989e12 / 2,             # BF16 dense: 494.5e12 MAC/s
    sram_bytes=80e9,                  # 80 GB HBM3
    sram_bw=3.35e12,                  # 3.35 TB/s HBM
    plane_dim=1,                      # 利用率按 100% 峰值（乐观）
    links_per_chip=1,
    link_bytes=900e9,                 # NVLink 900 GB/s
    link_bw=900e9,
    macc=0,                           # 不再使用（已改用 mac_per_s）
    power_w=700.0,                    # GPU TDP
    power_sys=1250.0,                 # 系统级（10 kW / 8 卡）
)
