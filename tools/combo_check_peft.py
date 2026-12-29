"""
Cleaner single-GPU LoRA x gradient-checkpointing check using HuggingFace peft.

This measures the same four configurations as tools/combo_check.py but with a
standard LoRA implementation. It is still a diagnostic: CUDA peak memory includes
allocator and autograd overheads that are not part of the paper's five-term model.
"""
import torch
from transformers import GPT2Config, GPT2LMHeadModel
from peft import LoraConfig, get_peft_model

DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
VOCAB, D, NHEAD, LAYERS, HP, T, B = 2048, 256, 4, 2, 1024, 512, 4


def build(use_lora):
    torch.manual_seed(0)
    cfg = GPT2Config(vocab_size=VOCAB, n_positions=T, n_embd=D, n_layer=LAYERS,
                     n_head=NHEAD, n_inner=HP, use_cache=False)
    model = GPT2LMHeadModel(cfg).to(DEV)
    if use_lora:
        model = get_peft_model(model, LoraConfig(
            r=8, lora_alpha=16, lora_dropout=0.0, bias='none',
            target_modules=['c_attn', 'c_proj', 'c_fc'], task_type='CAUSAL_LM'))
        model.print_trainable_parameters()
    return model


def enable_ckpt(model):
    base = model.get_base_model() if hasattr(model, 'get_base_model') else model
    base.gradient_checkpointing_enable()
    if hasattr(model, 'enable_input_require_grads'):
        model.enable_input_require_grads()


def run(use_lora=False, use_ckpt=False):
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    model = build(use_lora)
    if use_ckpt:
        enable_ckpt(model)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=1e-3)
    x = torch.randint(0, VOCAB, (B, T), device=DEV)
    if DEV == 'cuda':
        torch.cuda.reset_peak_memory_stats()
    saved = {'n': 0}
    def pack(t):
        saved['n'] += t.numel() * t.element_size()
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        out = model(input_ids=x, labels=x)
    loss = out.loss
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
    del model, opt, x, out, loss
    if DEV == 'cuda':
        torch.cuda.empty_cache()
    return peak, W, Gb, Ob, saved['n']


if __name__ == '__main__':
    print(f"device: {torch.cuda.get_device_name(0) if DEV=='cuda' else 'cpu'}; torch {torch.__version__}")
    rows = {}
    for name, lora, ckpt in [('baseline', False, False), ('LoRA', True, False),
                             ('ckpt', False, True), ('LoRA+ckpt', True, True)]:
        peak, W, Gb, Ob, sv = run(lora, ckpt)
        rows[name] = peak
        print(f"{name:10s} peak={peak/1e6:7.1f} MB   W={W/1e6:5.1f}  G={Gb/1e6:5.1f}  O={Ob/1e6:5.1f}  saved={sv/1e6:5.1f}")
    dL = rows['LoRA'] - rows['baseline']
    dC = rows['ckpt'] - rows['baseline']
    dLC = rows['LoRA+ckpt'] - rows['baseline']
    print(f"dLoRA={dL/1e6:.1f}  dCkpt={dC/1e6:.1f}  sum={(dL+dC)/1e6:.1f}  actual={dLC/1e6:.1f}  residual={(dLC-dL-dC)/1e6:.1f} MB")
