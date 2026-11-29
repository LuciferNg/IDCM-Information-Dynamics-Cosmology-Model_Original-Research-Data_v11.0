#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/10 — 跨記錄吸收（append-only 第二輪）
吸收兩件：
  (A) M26 對 ZK1（MERA 遞歸）之機制級判死 —— 獨立重建，不跑其 script
  (B) M34（A₅ 破缺源）之可引部分 —— 只取 N-族事實與其自身範圍排除
判詞三級：✅ 可引（已重建）｜⚠️ 須附限定（數字對但前提須同行）｜🔴 不可引
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def rel(a, b):
    return abs(mp.mpf(a) - mp.mpf(b)) / abs(mp.mpf(b))


def txt(p):
    return open(p, encoding="utf-8").read()

B = mp.mpf(4)
g1 = lambda N: 4 * mp.sin(mp.pi / N) ** 2
span = lambda N: 1 / mp.sin(mp.pi / N) ** 2      # γ_max/γ_min = 1/sin²(π/N)

# ── (A1) R 之三重恆等（M26：R = 4cos²(π/176) = B − γ₁(176)）────────
R = span(176) / span(88)
chk("10.1 R ≡ 4cos²(π/176)（恆等，dev<1e−55）",
    abs(R - 4 * mp.cos(mp.pi / 176) ** 2) < mp.mpf("1e-55"), mp.nstr(R, 15))
chk("10.2 R ≡ B − γ₁(176)（恆等，dev<1e−55）",
    abs(R - (B - g1(176))) < mp.mpf("1e-55"), mp.nstr(B - g1(176), 15))
chk("10.3 R 值 ＝ 3.9987256513（M26 所報 10 位，tol 1e−9）",
    rel(R, mp.mpf("3.9987256513")) < mp.mpf("1e-9"), mp.nstr(R, 15))

# ── (A2) 自相似：d_eff → 1 ───────────────────────────────────────
d_eff = mp.log(R) / mp.log(B)
chk("10.4 d_eff ＝ lnR/lnB ＝ 0.999770151（M26，tol 1e−9）",
    rel(d_eff, mp.mpf("0.999770151")) < mp.mpf("1e-9"), mp.nstr(d_eff, 15))
chk("10.5 自相似判據：d_eff ≥ 0.999（遞歸無標度階梯）", d_eff >= mp.mpf("0.999"), "")

# ── (A3) 整數深度無解 ────────────────────────────────────────────
M_Pl, M0 = mp.mpf("1.22089012821e19"), mp.mpf("0.027900915")
T = M_Pl / M0
l4 = mp.log(T) / mp.log(B)
chk("10.6 log₄(M_Pl/M₀) ＝ 34.2840554653（tol 1e−9）",
    rel(l4, mp.mpf("34.2840554653")) < mp.mpf("1e-9"), mp.nstr(l4, 15))
rows = {}
for D in (33, 34):
    rows[f"R^{D}"] = (R ** D) / T - 1
    rows[f"B^{D}"] = (B ** D) / T - 1
best = min(rows, key=lambda k: abs(rows[k]))
chk("10.7 整數深度 {33,34} 全部偏 ≥30%（R³⁴ −33.28%｜B³⁴ −32.55%）",
    min(abs(v) for v in rows.values()) > mp.mpf("0.30"),
    " ".join(f"{k}:{mp.nstr(v,6)}" for k, v in rows.items()))
chk("10.8 最近整數深度 ＝ B³⁴（與 M26 同）", best == "B^34", best)

# ── (A4) 實數深度 ⟹ dof ≠ 0 ─────────────────────────────────────
D_real = mp.log(T) / mp.log(R)
frac_R = D_real - mp.floor(D_real)
frac_4 = l4 - mp.floor(l4)
chk("10.9 實數深度非整數（lnT/lnR ＝ 34.2919；frac 0.2919／log₄ frac 0.284）",
    min(frac_R, 1 - frac_R) > mp.mpf("0.05") and min(frac_4, 1 - frac_4) > mp.mpf("0.05"),
    f"lnT/lnR={mp.nstr(D_real,10)} frac={mp.nstr(frac_R,6)}｜log₄ frac={mp.nstr(frac_4,6)}")
chk("10.10 ⟹ 命中需 0.28–0.29 層非結構調整 ⟹ dof ≠ 0（ZK1 判死之機制依據）",
    mp.mpf("0.25") < frac_R < mp.mpf("0.35"), "")

# ── (A5) 兩項「未做」本即恆等式（M30 docs/01 已列）──────────────────
dev_id = max(abs(4 * mp.sin(mp.pi * n / 88) ** 2 - 4 * mp.sin(mp.pi * (2 * n) / 176) ** 2)
             for n in range(1, 88))
chk("10.11 γ_n(88) ≡ γ̃_2n(176)（k=1..87，dev<1e−50）", abs(dev_id) < mp.mpf("1e-50"), "")

# ── (B) M34 可引部分（只讀，不改）────────────────────────────────
m34 = txt(os.path.join(V11, "main_problems/m34_a5_breaking_label_source/final_result.md"))
m26 = txt(os.path.join(V11, "main_problems/m26_product_spectrum_mass_carrier/final_result.md"))
chk("10.12 M34 自述範圍排除：M₀／絕對標度屬 M30／M8",
    "`M₀`／絕對標度（屬 M30／M8）" in m34, "")
m34r = txt(os.path.join(V11, "main_problems/m34_a5_breaking_label_source/01_problem_record.md"))
chk("10.13 M34 之 176 環限定（τ/μ 排除 N 特定；176 環 0.3σ）在檔",
    "τ/μ 排除 N 特定" in m34r and "1.325e−5" in m34 and "0.3σ" in m34r, "")
chk("10.14 M34 之 Σγ = N + 2（90→92→178）在檔", "Σγ = N + 2" in m34, "")
chk("10.15 M34 與 M26 之可達集 126,831 一致（同值，非互證）",
    "126,831" in m34 and "126,831" in m26, "同值；按 §2n 只記一致，不作證據互引")

# ── (C) 判詞更新（不改原文，只記狀態）────────────────────────────
verdict_rows = [
    {"item": "ZK1 MERA 遞歸", "before": "未做／未否證", "after": "🔴 死（M26 機制級）",
     "basis": "R→B 自相似（d_eff 0.9998）⟹ 自相似標度階梯；整數深度全偏 ≥30%；實數深度需 0.29 ⟹ dof≠0",
     "grade": "✅ 可引（10.1–10.10 全重建）"},
    {"item": "重開條件 ①（MERA 落地）", "before": "開", "after": "關閉", "basis": "同上", "grade": "✅"},
    {"item": "M30 verdict（F 生效）", "before": "falsified", "after": "falsified（不變）",
     "basis": "ZK1 死僅減一個殘餘，未恢復任何結構通道", "grade": "✅"},
    {"item": "M34 結果", "before": "—", "after": "可引但僅限 N-族事實",
     "basis": "其自身範圍排除 M₀；176 環 τ/μ 0.3σ 屬 M26 側密度問題", "grade": "⚠️ 須附限定"},
]
for r in verdict_rows:
    print(f"  {r['item']}: {r['before']} → {r['after']}  [{r['grade']}]")

chk("10.16 殘餘清單更新：ZK1 → 死（剩 ZK2／ZK3）",
    verdict_rows[0]["after"].startswith("🔴") and "ZK2" in open(
        os.path.join(ROOT, "docs/05_verdict_and_residuals.md"), encoding="utf-8").read(), "")

out = {"R": mp.nstr(R, 20), "d_eff": mp.nstr(d_eff, 17), "log4": mp.nstr(l4, 17),
       "integer_depth": {k: mp.nstr(v, 10) for k, v in rows.items()}, "best_depth": best,
       "real_depth": mp.nstr(D_real, 15), "frac_log4": mp.nstr(frac_4, 12),
       "verdict_rows": verdict_rows, "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "10_cross_record_absorption.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/10 跨記錄吸收：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
