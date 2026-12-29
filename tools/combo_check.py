"""
Single-GPU check of term-wise composition: LoRA x gradient checkpointing.

Measures peak CUDA memory for a tiny Transformer under four configurations:
baseline, +LoRA (parameter-efficient adapters), +gradient checkpointing, and both.
LoRA targets the state terms (G, O) and checkpointing the activation term (A), so
their effects should add if the terms are independent (the composition law).

Requires torch with CUDA.  This is a GPU sanity check, not a validation of the TSP.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
VOCAB, D, NHEAD, LAYERS, HP, T, B = 4096, 256, 4, 2, 1024, 512, 4
torch.manual_seed(0)
if DEV == 'cuda':
    torch.cuda.manual_seed_all(0)


class LoRALinear(nn.Module):
    def __init__(self, base, r=8):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)
        self.A = nn.Linear(base.in_features, r, bias=False)
        self.B = nn.Linear(r, base.out_features, bias=False)
        nn.init.kaiming_uniform_(self.A.weight, a=5 ** 0.5)
        nn.init.zeros_(self.B.weight)
        self.A.to(base.weight.device, base.weight.dtype)
        self.B.to(base.weight.device, base.weight.dtype)

    def forward(self, x):
        return self.base(x) + self.B(self.A(x))


def wrap(module, attr, r=8):
    setattr(module, attr, LoRALinear(getattr(module, attr), r=r))


class Tiny(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(VOCAB, D)
        self.layers = nn.ModuleList([
            nn.TransformerEncoderLayer(d_model=D, nhead=NHEAD, dim_feedforward=HP,
                                       dropout=0.0, batch_first=True) for _ in range(LAYERS)])
        self.ln = nn.LayerNorm(D)
        self.head = nn.Linear(D, VOCAB, bias=False)

    def forward(self, x, use_ckpt=False):
        h = self.emb(x)
        for layer in self.layers:
            if use_ckpt:
                h = torch.utils.checkpoint.checkpoint(layer, h, use_reentrant=False)
            else:
                h = layer(h)
        return self.head(self.ln(h))


def run(use_lora=False, use_ckpt=False):
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    torch.manual_seed(0)
    model = Tiny().to(DEV)
    if use_lora:
        for p in model.parameters():
            p.requires_grad_(False)
        for layer in model.layers:
            wrap(layer, 'linear1'); wrap(layer, 'linear2')
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-3)
    x = torch.randint(0, VOCAB, (B, T), device=DEV)
    if DEV == 'cuda':
        torch.cuda.reset_peak_memory_stats()
    saved = {'n': 0}
    def pack(t):
        saved['n'] += t.numel() * t.element_size()
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        logits = model(x, use_ckpt=use_ckpt)
    loss = F.cross_entropy(logits.reshape(-1, VOCAB), x.reshape(-1))
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    peak = torch.cuda.max_memory_allocated() if DEV == 'cuda' else 0
    W = sum(p.numel() * p.element_size() for p in model.parameters())
    Gb = sum(p.grad.numel() * p.grad.element_size() for p in model.parameters()
             if p.grad is not None)
    Ob = 0
    for st in opt.state.values():
        for v in st.values():
            if torch.is_tensor(v):
                Ob += v.numel() * v.element_size()
    del model, opt, x, logits, loss
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    return peak, W, Gb, Ob, saved['n']


if __name__ == '__main__':
    print(f"device: {torch.cuda.get_device_name(0) if DEV=='cuda' else 'cpu'}; torch {torch.__version__}")
    rows = {}
    for name, lora, ckpt in [('baseline', False, False), ('LoRA', True, False),
                             ('ckpt', False, True), ('LoRA+ckpt', True, True)]:
        peak, W, Gb, Ob, saved = run(lora, ckpt)
        rows[name] = peak
        print(f"{name:10s} peak={peak/1e6:7.1f} MB   W={W/1e6:5.1f}  G={Gb/1e6:5.1f}  O={Ob/1e6:5.1f}  saved={saved/1e6:5.1f}")
    dL = rows['LoRA'] - rows['baseline']
    dC = rows['ckpt'] - rows['baseline']
    dLC = rows['LoRA+ckpt'] - rows['baseline']
    print(f"delta LoRA={dL/1e6:.1f} MB, ckpt={dC/1e6:.1f} MB, "
          f"additive prediction={((dL+dC)/1e6):.1f} MB, actual={dLC/1e6:.1f} MB "
          f"(residual={(dLC-dL-dC)/1e6:.1f} MB)")
