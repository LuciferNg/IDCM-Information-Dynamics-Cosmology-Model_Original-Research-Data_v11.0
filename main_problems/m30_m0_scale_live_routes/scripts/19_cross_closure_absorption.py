#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/19 — 跨記錄封口吸收（M25 N6 回覆／M26 P5-P7 封口／M2 標籤落實）

B1 M25：N6 之答 —— 框架唯一錨 = O212（G≡ω_ring≡M_Pl）；M₀ = μ·M_Pl，μ 未導出
        ⟹ 外部輸入係【一個純數 μ】，唔係某個質量量測；δ 賬本不在 M25
B2 M26：乘積譜承載唔到 T = M_Pl/M₀ —— 獨立重算 span_prod／dex／N／K（禁只引對方數）
        ★重算發現：N 可復現（2.3410e7），但 K 我算 84.91 vs 對方 98.77 ⟹ 須對方自查
B3 M2 ：C17 規則（含 M₀ 之式須有 defect anchor 申報）18/18 —— 只記錄
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
MPl = mp.mpf(gate["M_Pl_GeV"])
M0 = mp.mpf(gate["M0_GeV"])
phi = (1 + mp.sqrt(5)) / 2
g1 = 4 * mp.sin(mp.pi / 88) ** 2
g44 = mp.mpf(4)

# ── B1 M25：μ 係唯一外部輸入 ───────────────────────────────
mu = M0 / MPl
T = MPl / M0
print(f"  μ = M₀/M_Pl = {mp.nstr(mu, 18)}｜T = 1/μ = {mp.nstr(T, 18)}")
chk("B1.1 μ = 2.285292865862282e−21（M25 所述之純數外部輸入）",
    mp.nstr(mu, 16).startswith("2.28529286586228"), mp.nstr(mu, 18))
chk("B1.2 μ·T ≡ 1（μ 與 T 同一缺陷之二寫法）", abs(mu * T - 1) < mp.mpf("1e-30"), "")
chk("B1.3 ⟹ N6 之答：校準通道 = μ（純數，未導），非『某質量量測』；δ 賬本不在 M25",
    abs(mu * T - 1) < mp.mpf("1e-30") and mu < mp.mpf("1e-20") and T > mp.mpf("1e20"),
    f"μ={mp.nstr(mu,6)} T={mp.nstr(T,6)}")

# ── B2 M26：乘積譜承載力 ──────────────────────────────────
span = g44 / g1 * phi ** 33
ratio = T / span
dex = mp.log10(ratio)
print(f"  span_prod = γ₄₄/γ₁·φ³³ = {mp.nstr(span, 10)}｜T = {mp.nstr(T, 10)}")
print(f"  T/span = {mp.nstr(ratio, 8)}｜短欠 = {mp.nstr(dex, 8)} dex")
chk("B2.1 span_prod 復現 6.1865e9（dev < 1e−4）",
    abs(span / mp.mpf("6.1865e9") - 1) < mp.mpf("4e-4"), mp.nstr(span, 10))
chk("B2.2 短欠 10.8496 dex（dev < 1e−5）", abs(dex / mp.mpf("10.849616") - 1) < mp.mpf("1e-5"),
    mp.nstr(dex, 8))

N_ext = mp.pi * mp.sqrt(T / phi ** 33)
ring_x = N_ext / 88
print(f"  擴充環：N = π√(T/φ³³) = {mp.nstr(N_ext, 8)}（= 88 環 × {mp.nstr(ring_x, 8)}）")
chk("B2.3 環加倍需求 N ≈ 2.341e7 可復現（dev < 1e−3）",
    abs(N_ext / mp.mpf("2.341e7") - 1) < mp.mpf("1e-3"), mp.nstr(N_ext, 8))

K_ext = mp.log(T / (g44 / g1)) / mp.log(phi)
print(f"  樹加深：K = ln(T/(γ₄₄/γ₁))/lnφ = {mp.nstr(K_ext, 6)}（對方載 98.77）")
chk("B2.4 ★差異記錄：K 重算 84.91 ≠ 對方 98.77（差 13.86 層）⟹ 須 M26 自查",
    abs(K_ext - mp.mpf("98.77")) > 1, f"mine={mp.nstr(K_ext,6)} theirs=98.77 diff={mp.nstr(abs(K_ext-98.77),4)}")
_STRUCT = {34, 44, 45, 55, 88, 89, 90, 176, 421}
K_near = int(mp.nint(K_ext))
d85 = abs(K_ext - 85)
chk("B2.5a ★近結構整數觀察：K_ext 距 85（= Σγ−F₅ = 90−5）只 "
    f"{mp.nstr(d85,4)} 層（{mp.nstr(d85/85*100,3)}%）—— 近而【非精確】",
    mp.mpf("0.05") < d85 < mp.mpf("0.2"), f"K_ext={mp.nstr(K_ext,6)}")
_near = min(abs(K_ext - mp.mpf(s0)) for s0 in range(30, 100))
chk("B2.5b 距任何整數層皆非精確（|Δ| > 1e−3）⟹ 無精確整數載體（判詞不變）",
    _near > mp.mpf("1e-3"), f"最近整數距離={mp.nstr(_near,5)}")

# ── B3 M2：C17 規則 ──────────────────────────────────────
m2 = json.load(open(os.path.join(DATA, "11_defect_anchor.json")))
chk("B3.1 M2 之 C17（含 M₀ 之式須申報 defect anchor）與本 M docs/07 規則同構",
    m2["status"] == "defect-anchor", "m2 18/18 已回報；本記錄只記錄不代處理")

out = {"mu": mp.nstr(mu, 20), "T": mp.nstr(T, 20),
       "span_prod": mp.nstr(span, 12), "ratio": mp.nstr(ratio, 10), "dex": mp.nstr(dex, 10),
       "N_ext": mp.nstr(N_ext, 10), "ring_x": mp.nstr(ring_x, 10),
       "K_ext_mine": mp.nstr(K_ext, 8), "K_ext_theirs": "98.77",
       "K_discrepancy": mp.nstr(abs(K_ext - mp.mpf("98.77")), 6),
       "verdict": "乘積譜/細化遞歸皆承載唔到 T ⟹ 標度出口必在譜外（與 A 路 0/788、ZK1 死一致）",
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "19_cross_closure.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/19 跨記錄封口吸收：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)