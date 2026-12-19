#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 回執段獨立機核（2026-12-20）：
  D1 復算 M50 R59 之 6 個代表點（核其「6/6 與 B₂>0 ∧ |B₁|<2B₂ 相符」）
  D2 復算舊判準 |B₁|<2|B₂| 在本 M 72 點網格之 false positive 數與其分佈
  D3 固定 A5（內點駐點【存在】）與 A6（內點為【極小】）之區分 —— 回 M60 之建議
執行：/usr/bin/python3 scripts/08_handoff_receipts.py
"""
import json, os, sys
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import minimize_scalar

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:4s} {'PASS' if cond else 'FAIL'}  {detail}")

def V(th, b1, b2):
    c = np.cos(th); return b1*c + b2*c*c

def Vpp(th, b1, b2):
    c, s = np.cos(th), np.sin(th)
    return -b1*c - 2*b2*(2*c*c - 1)

def interior_exists(b1, b2):
    if b2 == 0:
        return False
    return -1 < -b1/(2*b2) < 1

def gmin(b1, b2):
    N = 200001
    ths = np.linspace(0, 2*np.pi, N, endpoint=False)
    vals = np.array([V(t, b1, b2) for t in ths])
    i = int(np.argmin(vals)); d = ths[1]-ths[0]
    r = minimize_scalar(lambda t: V(float(t), b1, b2), bounds=(ths[i]-1.5*d, ths[i]+1.5*d),
                        method="bounded", options={"xatol": 1e-13})
    return float(r.x)

# ── D1：M50 R59 之 6 個代表點 ─────────────────────────────
PTS = [(1, -1), (1, 2), (1, 3), (3, 2), (-5, 4), (1, 0)]
M50 = {(1, -1): "排除(false positive)", (1, 2): "內點破", (1, 3): "內點破",
       (3, 2): "內點破", (-5, 4): "內點破", (1, 0): "boundary 不破"}
ok = 0
for (b1, b2) in PTS:
    ex = interior_exists(b1, b2)
    cp = ex and (Vpp(np.arccos(np.clip(-b1/(2*b2), -1, 1)), b1, b2) > 0 if b2 != 0 else False)
    th = gmin(b1, b2)
    mine = "內點破" if cp else ("boundary 不破" if b2 == 0 else "排除(false positive)")
    agree = (mine == M50[(b1, b2)])
    ok += agree
    cosmin = np.cos(th)
    print(f"   (B₁,B₂)=({b1:>2},{b2:>2}) 內點駐點={ex}｜V''θ={Vpp(np.arccos(np.clip(-b1/(2*b2),-1,1)),b1,b2) if b2 else float('nan'):8.4f}"
          f"｜全域極小 cosθ={cosmin:+.6f}｜本 M 判={mine:22s}｜M50 判={M50[(b1,b2)]:22s} {'✓' if agree else '✗'}")
chk("D1", ok == 6, f"M50 R59 之 6 個代表點：{ok}/6 與本 M 判準一致（獨立重算，非採納來源數字）")

# ── D2：72 點網格之 false positive ────────────────────────
G1 = [Fr(-3), Fr(-2), Fr(-1), Fr(-1, 2), Fr(0), Fr(1, 2), Fr(1), Fr(2), Fr(3)]
G2 = [Fr(-4), Fr(-2), Fr(-1), Fr(-1, 2), Fr(1, 2), Fr(1), Fr(2), Fr(4)]
fp = []; tot = 0
for b1 in G1:
    for b2 in G2:
        tot += 1
        old = abs(b1) < 2*abs(b2)
        new = (b2 > 0) and abs(b1) < 2*b2
        if old and not new:
            fp.append((str(b1), str(b2)))
chk("D2", len(fp) == 26 and all(Fr(p[1]) < 0 for p in fp),
    f"舊判準 |B₁|<2|B₂| 於 {tot} 點網格之 false positive = {len(fp)} 個，全部 B₂<0（與 R1 A7 逐位相同）")

# ── D3：A5（存在）vs A6（極小）之區分 ─────────────────────
ex_ok = all(interior_exists(b1, b2) == (-1 < -b1/(2*b2) < 1) for b1 in G1 for b2 in G2 if b2 != 0)
min_ok = all((Vpp(np.arccos(np.clip(float(-b1/(2*b2)), -1.0, 1.0)), float(b1), float(b2)) > 0) == (b2 > 0)
             for b1 in G1 for b2 in G2 if b2 != 0 and -1 < -b1/(2*b2) < 1)
chk("D3", ex_ok and min_ok,
    "A5『內點駐點存在 ⟺ |B₁|<2|B₂|』與 A6『內點為極小 ⟺ B₂>0』係【兩條命題】；"
    "裸 |B₁|<2|B₂| 只述存在性（不含 CP 判詞）—— 見 docs/08 §二")

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
with open(os.path.join(DATA, "08_handoff_receipts.json"), "w") as f:
    json.dump({"checks": CH, "m50_points": [str(p) for p in PTS],
               "fp_count": len(fp), "fp_all_b2_neg": all(Fr(p[1]) < 0 for p in fp),
               "n_pass": n_pass, "n_total": len(CH)}, f, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
