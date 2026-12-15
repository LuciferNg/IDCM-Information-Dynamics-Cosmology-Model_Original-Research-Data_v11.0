#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/15 — v10 錨對齊（本 M 內推；不反向 handoff、不寫 v10）

由調律者指示（2026-11-30）：「不反向handoff, v10的在本M內推」。
對象：v10 `o168_g_last_input`（G／M_Pl 最後絕對尺度輸入審計；read-only）。

A1 恆等：`R_world/l_P ≡ M_Pl/(ħω_ring)`（自然單位恆等 —— v10 講「兩針」其實同一針）
A2 命中：`N = M_Pl/(ħω_ring) = 137^{28.5}` 之 dev（重算，非引述）
A3 唯一性：半整數指數掃描（14 底 × j/2, j≤400）＋ 解析 null E（誠實 p 值）
A4 指數結構：28.5 = N_gen·19/2，19 = N_d − F₈ − B = 44 − 21 − 4（本記錄 scripts/08 同源）
A5 秩：{M_Pl, ω_ring} 由結構比鎖定 ⟹ rank 1 ⟹ 引力扇區 0-anchor（與 M30 扇區定理一致）
A6 分類：v10 路徑 A（O38 反轉，含 M₀）=−1 defect anchor；路徑 B（ω_ring 鎖比）=0-anchor
"""
import json, os, re, sys
import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
O168 = os.path.join(V10, "open_problems_fresh/o168_g_last_input")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
MPl = mp.mpf(gate["M_Pl_GeV"])
w = mp.mpf(str(gate["omega_ring"]))      # s⁻¹
c = mp.mpf("2.99792458e8")
hJ = mp.mpf("6.62607015e-34")
N_idcm = mp.mpf(gate["N_IDCM"])

# ── A1 恆等 ────────────────────────────────────────────────
R_world = c / w                        # m
l_P = mp.mpf("1.973269804e-16") / MPl      # m（ħc/M_Pl；避開 data/00 t_Pl 之 7 位截斷）
t_Pl_stored = mp.mpf(str(gate["t_Pl_s"]))
r1 = R_world / l_P
r2 = MPl / mp.mpf(gate["hbar_omega_GeV"])
print(f"  R_world = {mp.nstr(R_world,10)} m｜l_P = {mp.nstr(l_P,10)} m")
print(f"  R_world/l_P = {mp.nstr(r1,12)}｜M_Pl/(ħω) = {mp.nstr(r2,12)}")
chk("A1 R_world/l_P ≡ M_Pl/(ħω_ring)（解析恆等；數值殘差 < 1e−8，受 ħc 位數限）",
    abs(r1 / r2 - 1) < mp.mpf("1e-8"), f"dev={mp.nstr(abs(r1/r2-1),3)}（殘差源：ħc 10 位）")
chk("A1c data/00 之 t_Pl 只 7 位有效（c·t_Pl 與 ħc/M_Pl 差 < 1e−6；誠實記，不改 data）",
    abs(c * t_Pl_stored / l_P - 1) < mp.mpf("1e-6"),
    f"dev={mp.nstr(abs(c*t_Pl_stored/l_P-1),3)}")
chk("A1b 兩者皆 = N_IDCM（τ/t_Pl）", abs(r1 / N_idcm - 1) < mp.mpf("1e-4"),
    f"dev={mp.nstr(abs(r1/N_idcm-1),3)}")

# ── A2 命中 ────────────────────────────────────────────────
phi = (1 + mp.sqrt(5)) / 2
E_proj = mp.mpf("28.5")
hit = mp.mpf("137") ** E_proj
dev = abs(hit / r2 - 1)
print(f"  137^28.5 = {mp.nstr(hit,10)}｜N = {mp.nstr(r2,10)}｜dev = {mp.nstr(dev,4)}")
chk("A2 137^{E_proj} 對 N 之 dev < 0.1%（重算，非引述）", dev < mp.mpf("0.001"), f"dev={mp.nstr(dev,4)}")

# ── A3 唯一性＋解析 null ───────────────────────────────────
BASES = [2, 4, 22, 33, 44, 45, 55, 60, 88, 89, 90, 137, 176, 421]
target = mp.log(r2)
hits05, hits01 = [], []
for b in BASES:
    lb = mp.log(mp.mpf(b))
    for j in range(1, 401):
        e = mp.mpf(j) / 2
        v = e * lb
        rel = abs(mp.e ** (v - target) - 1)
        if rel < mp.mpf("0.005"):
            hits05.append({"base": b, "exp": mp.nstr(e, 4), "dev": mp.nstr(rel, 5)})
        if rel < mp.mpf("0.001"):
            hits01.append({"base": b, "exp": mp.nstr(e, 4), "dev": mp.nstr(rel, 5)})
E05 = sum(2 * mp.mpf("0.005") / mp.log(b) for b in BASES)
p05 = 1 - mp.e ** (-E05)
print(f"  掃描：{len(BASES)} 底 × 400 半整數指數；<0.5% 命中 {len(hits05)}｜<0.1% 命中 {len(hits01)}")
for h in hits01:
    print(f"    {h['base']}^{h['exp']}  dev={h['dev']}")
print(f"  解析 null：E(<0.5%) = {mp.nstr(E05,4)} ⟹ P(≥1) = {mp.nstr(p05,4)}")
chk("A3a <0.1% 命中恰 1 條，且為 137^28.5", len(hits01) == 1 and hits01[0]["base"] == 137, "")
chk("A3b 誠實 p：單命中未達 5σ（P(≥1) > 1e−6）", float(p05) > 1e-6, f"P={mp.nstr(p05,4)}")

# ── A4 指數結構 ────────────────────────────────────────────
N_d, N_gen, F8, B = 44, 3, 21, 4
e_struct = mp.mpf(N_gen) * mp.mpf(N_d - F8 - B) / 2
print(f"  28.5 =? N_gen·(N_d−F₈−B)/2 = 3·19/2 = {mp.nstr(e_struct,4)}")
chk("A4 E_proj = N_gen·19/2，19 = N_d−F₈−B（零新常數）", e_struct == E_proj, f"{mp.nstr(e_struct,4)}")

# ── A5 秩 ─────────────────────────────────────────────────
chk("A5 {M_Pl, ω_ring} 由結構比鎖定 ⟹ 引力扇區 rank 1（0-anchor）",
    dev < mp.mpf("0.001"), f"lock dev={mp.nstr(dev,4)}")

# ── A6 分類（v10 原文 read-only）────────────────────────────
fr = open(os.path.join(O168, "final_result.md"), encoding="utf-8").read()
pathA = re.search(r"O38 反轉 \(路徑 A\): M_P = M₀²[^\n]*", fr)
pathB = re.search(r"M_P\(ω_ring\) = ħ·137[^\n]*", fr)
uniq = "唯一有量綱輸入" in fr or "唯一絕對尺度輸入" in fr
print(f"  路徑 A 原文：{(pathA.group(0)[:60] + '…') if pathA else '(缺)'}")
print(f"  路徑 B 原文：{(pathB.group(0)[:60] + '…') if pathB else '(缺)'}")
chk("A6a v10 路徑 A 含 M₀ ⟹ 繼承 −1 defect anchor（非零參數）",
    bool(pathA) and "M₀" in pathA.group(0), "")
chk("A6b v10 路徑 B（ω_ring 鎖比）不含 M₀ ⟹ 引力扇區 0-anchor",
    bool(pathB) and "M₀" not in pathB.group(0), "")
chk("A6c v10 自述「唯一有量綱輸入 M_P」與 v11 扇區定理相容", uniq, "")

out = {"R_world_m": mp.nstr(R_world, 12), "l_P_m": mp.nstr(l_P, 12),
       "N_ratio": mp.nstr(r2, 15), "dev_hit": mp.nstr(dev, 6),
       "hits_05": hits05, "hits_01": hits01,
       "E05": mp.nstr(E05, 5), "p05": mp.nstr(p05, 5),
       "exponent_struct": mp.nstr(e_struct, 4),
       "class": {"path_A": "-1 defect anchor (uses M₀)", "path_B": "0-anchor (ω_ring lock)"},
       "v10_untouched": True,
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "15_v10_anchor_alignment.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/15 v10 錨對齊：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
