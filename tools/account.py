#!/usr/bin/env python3
"""Command-line interface for the resource-accounting model.

Examples:
  python tools/account.py --list
  python tools/account.py --model 6.74 --chips 1024 --mode lora16_fp16 --shard zero3
  python tools/account.py --model 6.74 --min-chips --mode full_fp16 --shard zero3
"""
import argparse
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, '..', 'model'))
import modelcfg
import resmodel


def parse_count(s):
    s = str(s).strip().replace(',', '')
    mult = {'k': 1e3, 'm': 1e6, 'b': 1e9, 't': 1e12}
    if s and s[-1].lower() in mult:
        return int(float(s[:-1]) * mult[s[-1].lower()])
    return int(float(s))


def pick_model(spec):
    cfgs = modelcfg.configs()
    if spec.startswith('idx:'):
        idx = int(spec[4:])
        return cfgs[idx]
    if spec.endswith(('B', 'b')):
        spec = spec[:-1]
    try:
        target = float(spec) * 1e9
    except ValueError:
        raise SystemExit(f"unknown model spec {spec!r}; use a size like 6.74 or --list")
    return min(cfgs, key=lambda c: abs(c['P'] - target))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--model', default='6.74', help="model size like 6.74 (B), or idx:N (see --list)")
    ap.add_argument('--list', action='store_true', help='list the eleven configurations and exit')
    ap.add_argument('--mode', default='full_fp16', choices=sorted(resmodel.MODES))
    ap.add_argument('--optimizer', default='adam_fp32', choices=sorted(resmodel.OPTIMIZERS))
    ap.add_argument('--shard', default='zero3', choices=['none', 'zero1', 'zero2', 'zero3'])
    ap.add_argument('--chips', type=int, default=1024)
    ap.add_argument('--min-chips', action='store_true', help='print the minimum chip count to fit')
    ap.add_argument('--batch', default='2M', help='tokens per step (e.g. 2M, 2000000)')
    ap.add_argument('--seq', type=int, default=2048)
    ap.add_argument('--tp-max', type=int, default=resmodel.TP_MAX)
    ap.add_argument('--ckpt', action='store_true', default=True)
    ap.add_argument('--no-ckpt', dest='ckpt', action='store_false')
    a = ap.parse_args()

    cfgs = modelcfg.configs()
    if a.list:
        print(f"{'idx':>3}{'P (B)':>9}{'L':>4}{'H':>6}{'Hp':>7}{'heads':>6}")
        for i, c in enumerate(cfgs):
            print(f"{i:>3}{c['P']/1e9:>9.2f}{c['L']:>4}{c['H']:>6}{c['Hp']:>7}{c['N']:>6}")
        return
    c = pick_model(a.model)
    B = parse_count(a.batch)
    T = a.seq
    hw = resmodel.HW
    print(f"model: {c['P']/1e9:.2f}B  (L={c['L']}, H={c['H']}, H'={c['Hp']}, heads={c['N']})")
    print(f"config: mode={a.mode}, optimizer={a.optimizer}, shard={a.shard}, ckpt={a.ckpt}, "
          f"N={a.chips}, batch={B:,}, T={T}, tp_max={a.tp_max}")
    if a.min_chips:
        n = resmodel.chips_needed(c, a.mode, T, None, a.ckpt, B, a.tp_max, a.optimizer, a.shard)
        print(f"min chips to fit: {n}")
    r = resmodel.best(c, a.mode, a.chips, B, T, ckpt=a.ckpt, tp_max=a.tp_max,
                      optimizer=a.optimizer, shard=a.shard, hw=hw)
    if r is None:
        print(f"infeasible at N={a.chips}")
        return
    print(f"best layout: stages={r['stages']}, tp={r['tp']}, dp={r['dp']}; "
          f"memory={r['mem_total']/1e6:.1f} MB of {hw['sram_bytes']/1e6:.0f} MB "
          f"({r['mem_ratio']*100:.1f}%)")
    print("terms (MB): " + ", ".join(f"{k}={v/1e6:.1f}" for k, v in r['terms'].items()))
    print(f"fits={r['fits']}, binding={r['binding']}, step={r['T_step']*1e3:.1f} ms, "
          f"compute={r['T_compute']*1e3:.1f} ms, comm={r['T_comm']*1e3:.1f} ms")


if __name__ == '__main__':
    main()
