import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
FIGDIR = os.path.join(_HERE, '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)
"""
实验 A/B · 检验「我们改的是调度，不是数学」
  A：激活重算前后，梯度是否一致
  B：同一配置跑两次，是否逐位可复现
"""
import numpy as np

rng = np.random.default_rng(0)

# ================= 实验 A：重算 vs 保存 的梯度等价性 =================
print("="*70)
print("实验 A · 激活重算前后梯度是否一致")
print("="*70)

B, D, H, O = 16, 32, 64, 8
x  = rng.standard_normal((B, D)).astype(np.float32)
W1 = rng.standard_normal((D, H)).astype(np.float32) * 0.1
W2 = rng.standard_normal((H, O)).astype(np.float32) * 0.1
tgt = rng.standard_normal((B, O)).astype(np.float32)


def train_step(save_activation: bool):
    # ---- forward ----
    z = x @ W1
    h = np.maximum(z, 0)
    y = h @ W2
    loss = np.mean((y - tgt) ** 2)

    # ---- backward ----
    dy = 2.0 * (y - tgt) / y.size
    dW2 = h.T @ dy
    dh = dy @ W2.T
    if not save_activation:                       # 只用这一步做区分
        z = x @ W1
        h = np.maximum(z, 0)                      # 重新算一遍
    dz = dh * (z > 0).astype(np.float32)
    dW1 = x.T @ dz
    return loss, dW1, dW2


loss_save, dW1_save, dW2_save = train_step(save_activation=True)
loss_rec,  dW1_rec,  dW2_rec  = train_step(save_activation=False)

print(f"  loss   : 保存 {loss_save:.10f}   重算 {loss_rec:.10f}")
print(f"  dW1 逐位相等 : {np.array_equal(dW1_save, dW1_rec)}")
print(f"  dW2 逐位相等 : {np.array_equal(dW2_save, dW2_rec)}")
print(f"  dW1 最大绝对差 : {np.max(np.abs(dW1_save - dW1_rec)):.3e}")
print(f"  dW2 最大绝对差 : {np.max(np.abs(dW2_save - dW2_rec)):.3e}")


# ================= 实验 B：确定性可复现 =================
print()
print("="*70)
print("实验 B · 同一配置跑两次，是否逐位可复现")
print("="*70)

def run_training(steps=20, seed=0):
    r = np.random.default_rng(seed)
    W1 = r.standard_normal((D, H)).astype(np.float32) * 0.1
    W2 = r.standard_normal((H, O)).astype(np.float32) * 0.1
    xx = r.standard_normal((B, D)).astype(np.float32)
    tt = r.standard_normal((B, O)).astype(np.float32)
    losses = []
    for _ in range(steps):
        z = xx @ W1
        h = np.maximum(z, 0)
        y = h @ W2
        loss = np.mean((y - tt) ** 2)
        losses.append(loss)
        dy = 2.0 * (y - tt) / y.size
        dW2 = h.T @ dy
        dh = dy @ W2.T
        dz = dh * (z > 0).astype(np.float32)
        dW1 = xx.T @ dz
        W1 = W1 - 0.01 * dW1
        W2 = W2 - 0.01 * dW2
    return losses, W1, W2

l1, a1, b1 = run_training()
l2, a2, b2 = run_training()
print(f"  loss 轨迹逐位相等 : {np.array_equal(np.array(l1), np.array(l2))}")
print(f"  W1 逐位相等      : {np.array_equal(a1, a2)}")
print(f"  W2 逐位相等      : {np.array_equal(b1, b2)}")
print(f"  loss 从 {l1[0]:.4f} 降到 {l1[-1]:.4f}（20 步）")
