"""
Single-GPU calibration of the memory constants used by the resource model.

This is a **calibration** of the model's per-parameter and activation terms
against a real PyTorch/AdamW run, not a validation of a deterministic on-chip
device.  Requires torch with CUDA; run from the repo root:

    python tools/gpu_calibration.py
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
torch.manual_seed(0)
if DEV == 'cuda':
    torch.cuda.manual_seed_all(0)


def nbytes(t):
    return t.numel() * t.element_size()


# ---------- A. per-parameter bytes (AdamW) ----------
def per_param(d=1024, batch=16, dtype=torch.float32):
    model = nn.Sequential(nn.Linear(d, d), nn.GELU(), nn.Linear(d, d)).to(DEV).to(dtype)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3)
    P = sum(p.numel() for p in model.parameters())
    w = sum(nbytes(p) for p in model.parameters())
    x = torch.randn(batch, d, device=DEV, dtype=dtype)
    y = torch.randn(batch, d, device=DEV, dtype=dtype)
    loss = ((model(x) - y) ** 2).mean()
    loss.backward()
    g = sum(nbytes(p.grad) for p in model.parameters() if p.grad is not None)
    opt.step()
    states = {}
    for st in opt.state.values():
        for k, v in st.items():
            if torch.is_tensor(v):
                states[k] = states.get(k, 0) + nbytes(v)
    o = sum(states.values())
    print(f"[per-param] {str(dtype):>14s}  P={P:,}")
    print(f"  weights {w/P:6.2f} B/param, grads {g/P:6.2f} B/param, "
          f"optimizer {o/P:6.2f} B/param, total {(w+g+o)/P:6.2f} B/param")
    print("  optimizer states: " + ", ".join(f"{k}={v/P:.2f}" for k, v in states.items()))
    return (w + g + o) / P


# ---------- B. activation term (Transformer) ----------
class TinyTransformer(nn.Module):
    def __init__(self, vocab=4096, d=256, nhead=4, layers=2, Hp=1024, T=512):
        super().__init__()
        self.emb = nn.Embedding(vocab, d)
        self.layer_list = nn.ModuleList([
            nn.TransformerEncoderLayer(d_model=d, nhead=nhead, dim_feedforward=Hp,
                                       dropout=0.0, batch_first=True)
            for _ in range(layers)])
        self.ln = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)

    def forward(self, x, use_ckpt=False):
        h = self.emb(x)
        for layer in self.layer_list:
            if use_ckpt:
                h = torch.utils.checkpoint.checkpoint(layer, h, use_reentrant=False)
            else:
                h = layer(h)
        return self.head(self.ln(h))


def act_run(B=4, T=512, d=256, nhead=4, layers=2, Hp=1024, vocab=4096, use_ckpt=False):
    model = TinyTransformer(vocab, d, nhead, layers, Hp, T).to(DEV)
    x = torch.randint(0, vocab, (B, T), device=DEV)
    if DEV == 'cuda':
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.empty_cache()
    saved = {'n': 0}
    def pack(t):
        saved['n'] += nbytes(t)
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda x: x):
        logits = model(x, use_ckpt=use_ckpt)
    loss = F.cross_entropy(logits.reshape(-1, vocab), x.reshape(-1))
    loss.backward()
    peak = torch.cuda.max_memory_allocated() if DEV == 'cuda' else 0
    P = sum(p.numel() for p in model.parameters())
    wb = sum(nbytes(p) for p in model.parameters())
    gb = sum(nbytes(p.grad) for p in model.parameters() if p.grad is not None)
    a_tok = 20 * d + 6 * Hp + 2 * T * nhead
    formula = layers * B * T * a_tok
    print(f"[act] ckpt={use_ckpt}: P={P:,}, w={wb/1e6:.1f} MB, g={gb/1e6:.1f} MB, "
          f"saved={saved['n']/1e6:.1f} MB, peak={peak/1e6:.1f} MB, "
          f"formula A={formula/1e6:.1f} MB (a_tok={a_tok} B/tok/layer)")
    del model
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    return peak, wb, gb, formula, saved['n'], P


print("device:", torch.cuda.get_device_name(0) if DEV == 'cuda' else 'cpu')
print("torch:", torch.__version__)
per_param(d=1024, batch=16, dtype=torch.float32)
per_param(d=1024, batch=16, dtype=torch.float16) if DEV == 'cuda' else None
act_run(use_ckpt=False)
act_run(use_ckpt=True)

MULTI = [
    dict(B=2, T=256, d=128, nhead=2, layers=1, Hp=512),
    dict(B=2, T=512, d=256, nhead=4, layers=2, Hp=512),
    dict(B=4, T=512, d=256, nhead=4, layers=2, Hp=1024),
    dict(B=4, T=512, d=256, nhead=4, layers=2, Hp=2048),
    dict(B=2, T=1024, d=256, nhead=4, layers=2, Hp=1024),
    dict(B=4, T=512, d=256, nhead=4, layers=4, Hp=1024),
    dict(B=2, T=512, d=512, nhead=8, layers=2, Hp=2048),
    dict(B=1, T=256, d=128, nhead=2, layers=1, Hp=512),
    dict(B=4, T=256, d=128, nhead=2, layers=2, Hp=512),
    dict(B=8, T=256, d=128, nhead=2, layers=2, Hp=512),
    dict(B=1, T=512, d=256, nhead=4, layers=1, Hp=1024),
    dict(B=8, T=512, d=256, nhead=4, layers=1, Hp=1024),
    dict(B=2, T=256, d=256, nhead=4, layers=2, Hp=512),
    dict(B=2, T=256, d=256, nhead=4, layers=2, Hp=2048),
    dict(B=2, T=512, d=384, nhead=6, layers=2, Hp=1024),
    dict(B=4, T=256, d=384, nhead=6, layers=2, Hp=1024),
    dict(B=1, T=1024, d=128, nhead=2, layers=1, Hp=512),
    dict(B=2, T=256, d=128, nhead=2, layers=3, Hp=512),
    dict(B=4, T=256, d=256, nhead=4, layers=1, Hp=1024),
    dict(B=6, T=512, d=256, nhead=4, layers=2, Hp=1024),
]

print()
print("[multi] activation: saved tensors vs formula A = L*B*T*(20H + 6H' + 2T*N_h)")
print(f"{'B':>2}{'T':>5}{'d':>5}{'L':>3}{'Hp':>6}{'P':>10}{'saved':>9}{'A':>8}{'ratio':>7}")
for cfg in MULTI:
    try:
        peak, wb, gb, formula, saved, P = act_run(use_ckpt=False, **cfg)
    except RuntimeError as e:
        print("  skip", cfg, "--", str(e).split('\n')[0][:70])
        if DEV == 'cuda':
            torch.cuda.empty_cache()
        continue
    print(f"{cfg['B']:>2}{cfg['T']:>5}{cfg['d']:>5}{cfg['layers']:>3}{cfg['Hp']:>6}"
          f"{P:>10,}{saved/1e6:>9.1f}{formula/1e6:>8.1f}{saved/formula:>7.2f}")
