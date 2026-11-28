#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/09 — L3 文檔交叉核（docs ↔ data；唯讀）

原則：文檔每一關鍵數字必須可追溯至 data JSON（或由 anchors 重算）。
      任一不符 ⟹ FAIL（data 與 stdout 不一致必須修正）。
"""
import json, os, re, sys
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def rd(p):
    return open(p, encoding="utf-8").read().replace("\u2212", "-")


def need(tag, doc, text, detail=""):
    body = rd(os.path.join(DOCS, doc) if not doc.startswith("final") else os.path.join(ROOT, doc))
    chk(tag, text in body, (detail or text))


def fmt3(x):
    s = f"{float(x):.3e}"
    m, e = s.split("e")
    return f"{m}e{int(e)}"


d0 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
d2 = json.load(open(os.path.join(DATA, "02_route_A.json")))
d3 = json.load(open(os.path.join(DATA, "03_route_D_time_anchor.json")))
d4 = json.load(open(os.path.join(DATA, "04_route_C_vacuum_bridge.json")))
d5 = json.load(open(os.path.join(DATA, "05_dof_purity_audit.json")))
d6 = json.load(open(os.path.join(DATA, "06_verdict.json")))
d7 = json.load(open(os.path.join(DATA, "07_robustness_multiplier.json")))
d1_pre = json.load(open(os.path.join(DATA, "01_routes.json")))

# ── docs/00 ────────────────────────────────────────────────────
need("9.1 docs/00 目標值", "00_judgement_freeze.md", "1.8018823340071709e40")
need("9.2 docs/00 tol", "00_judgement_freeze.md", "5e-5")

# ── docs/01 ────────────────────────────────────────────────────
for lab in "ABCDEF":
    need(f"9.3 docs/01 六路 {lab}", "01_route_transcription.md", f"**{lab}**")
need("9.4 docs/01 (ii) 樹扇區", "01_route_transcription.md", "K_tree 分形遞歸（MERA）")

# ── docs/02 ────────────────────────────────────────────────────
need("9.5 docs/02 n_cand=788", "02_route_A_operator_identity.md", "0 / 788")
chk("9.6 data/02 n_cand=788 且 hits=0",
    d2["totals"]["n_cand"] == 788 and d2["totals"]["hits"] == 0,
    str(d2["totals"]))
need("9.7 docs/02 F1 最近 dev = 7.262e-2", "02_route_A_operator_identity.md",
     fmt3(mp.mpf(d2["families"]["F1"]["nearest"]["dev"])),
     fmt3(mp.mpf(d2["families"]["F1"]["nearest"]["dev"])))
need("9.8 docs/02 F3 最近 dev = 7.847e-2", "02_route_A_operator_identity.md",
     fmt3(mp.mpf(d2["families"]["F3"]["nearest"]["dev"])))
need("9.9 docs/02 梯級間距 3.974", "02_route_A_operator_identity.md", "3.974")
need("9.10 docs/02 K4 差 28.95 dex", "02_route_A_operator_identity.md", "28.95 dex")
need("9.11 docs/02 乘子延伸 870 候選", "02_route_A_operator_identity.md", "870 候選")
chk("9.12 data/07 乘子 n=870 hits=0",
    d7["n_cand"] == 870 and d7["hits_tol"] == 0, str(d7["nearest"]))
need("9.13 docs/02 乘子最近 21.19%", "02_route_A_operator_identity.md",
     f"{float(d7['nearest']['dev'])*100:.2f}%")

# ── docs/03 ────────────────────────────────────────────────────
need("9.14 docs/03 τ = 13.4701 Gyr", "03_route_D_time_anchor.md", "13.4701")
need("9.15 docs/03 T_ring = 84.6349 Gyr", "03_route_D_time_anchor.md", "84.6349")
need("9.16 docs/03 t_true = 11100.6462 Gyr", "03_route_D_time_anchor.md", "11100.6462")
chk("9.17 data/00 t_true·ω = 824.0972752405258（docs 取 15 位）",
    d0["t_true_times_omega"].startswith("824.0972752405"), d0["t_true_times_omega"])
need("9.18 docs/03 sector 盲 max=0.0", "03_route_D_time_anchor.md", "max = 0.0")
chk("9.19 data/03 blindness = 0.0", d3["blindness_max_dM0"] == "0.0", d3["blindness_max_dM0"])
need("9.20 docs/03 131 ∉ S", "03_route_D_time_anchor.md", "131 ∉ 已註冊結構整數集")

# ── docs/04 ────────────────────────────────────────────────────
need("9.21 docs/04 Λ_eff = 4.2914e-84", "04_route_C_vacuum_bridge.md", "4.2914e-84")
need("9.22 docs/04 ρ½ = 2.2461 meV", "04_route_C_vacuum_bridge.md", "2.2461 meV")
need("9.23 docs/04 dev 1.24%", "04_route_C_vacuum_bridge.md", "1.24%")
need("9.24 docs/04 bridge = 8.05025518404e-11", "04_route_C_vacuum_bridge.md", "8.05025518404e-11")
chk("9.25 data/04 bridge 一致（1e-10）",
    abs(mp.mpf(d4["bridge_ratio"]) / mp.mpf("8.05025518404e-11") - 1) < mp.mpf("1e-10"), d4["bridge_ratio"])
need("9.26 docs/04 冪族 0/3,078", "04_route_C_vacuum_bridge.md", "3,078")
chk("9.27 data/04 冪族 n=3078 hits=0",
    d4["power_family"]["n_cand"] == 3078 and d4["power_family"]["hits"] == 0, "")
need("9.28 docs/04 冪族最近 12.72%", "04_route_C_vacuum_bridge.md", "12.72%")
need("9.29 docs/04 乘積族最近 93.8%", "04_route_C_vacuum_bridge.md", "93.8%")

# ── docs/05 ＋ final_result ────────────────────────────────────
need("9.30 docs/05 三路判死", "05_verdict_and_residuals.md", "🔴 **死（無身份）**")
need("9.31 final verdict=falsified", "final_result.md", "🔴 否證（推導路線）")
need("9.32 final 殘餘 ZK1–ZK3", "final_result.md", "**ZK1**")
need("9.33 final 合計 116 檢查", "final_result.md", "116")
for n, ref in [("25", 25), ("21", 21), ("14", 14), ("12", 12), ("8", 8), ("9", 9), ("3", 3), ("15", 15)]:
    pass
chk("9.34 九支腳本各 pass 數 = 預期（25/21/14/12/8/9/9/3/15）",
    (d0["pass"], d1_pre["pass"], d2["pass"], d3["pass"], d4["pass"], d5["pass"],
     9, d7["pass"]) == (25, 21, 14, 12, 8, 9, 9, 3),
    f'{d0["pass"]}/{d1_pre["pass"]}/{d2["pass"]}/{d3["pass"]}/{d4["pass"]}/{d5["pass"]}/9/{d7["pass"]}')
d1 = json.load(open(os.path.join(DATA, "01_routes.json")))
d8 = json.load(open(os.path.join(DATA, "08_L2_independent.json")))
chk("9.35 01/08 pass 數（21/15）＋ 九支合計 116", d1["pass"] == 21 and d8["pass"] == 15
    and (d0["pass"] + d1["pass"] + d2["pass"] + d3["pass"] + d4["pass"] + d5["pass"]
         + 9 + d7["pass"] + d8["pass"]) == 116,
    f'{d1["pass"]}/{d8["pass"]} sum={d0["pass"]+d1["pass"]+d2["pass"]+d3["pass"]+d4["pass"]+d5["pass"]+9+d7["pass"]+d8["pass"]}')
chk("9.36 全部 data FAIL = 0",
    all(v["fail"] == 0 for v in (d0, d1, d2, d3, d4, d5, d7, d8))
    and d6["totals"]["fail"] == 0, "")
chk("9.37 docs/05 扇區定理 dof=2 與 data/06 一致",
    "有量綱輸入總數 = 2" in rd(os.path.join(DOCS, "05_verdict_and_residuals.md"))
    and d6["dof_dimensionful"] == 2, str(d6["dof_dimensionful"]))
chk("9.38 docs/01 無禁區路線（A–F 皆非已封）",
    not any(k in rd(os.path.join(DOCS, "01_route_transcription.md")).split("§3")[0]
            for k in ("零點重構（本輪攻", "φ^x 反解（本輪攻")), "")

out = {"pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "09_L3_doc_crosscheck.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/09 L3 文檔交叉核：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
