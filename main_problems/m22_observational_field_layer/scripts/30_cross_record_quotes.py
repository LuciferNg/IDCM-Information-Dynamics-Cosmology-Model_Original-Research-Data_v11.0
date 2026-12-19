#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/30 — 跨記錄引述值登記檔（讓 trace_sweep 有家可查）
==============================================================
本 M 文檔引述兄弟記錄之數值（M17／M28／M6 交付原文）以及 M22 早期一次性診斷值。
此類值**非本 M 推導**、亦不入本 M data，故 trace_sweep 會報孤兒。
本檔把它們逐條登記（值 ＋ 來源 pid ＋ 來源檔 ＋ register 時戳 ＋ 語義 ＋ rederived），
令溯源掃描可命中，同時保持「引用／非重算」語義。

禁：不得把此類值當本 M 判據（判據一律用本 M scripts/13／26／27／28／29 之產物）。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
OUT = os.path.join(DATA, "30_cross_record_quotes.json")   # 產物: data/30_cross_record_quotes.json
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


# (值字串, 來源 pid, 來源檔／節, register 時戳, 語義)
Q = [
    # ── M17 判詞（12-01／12-03 交付） ─────────────────────────────
    ("-1.1949", "M17", "final_result（f 之 ΛCDM 相容 z）", "2026-11-30T15:32:02", "觀測 f 對 ΛCDM 之 z"),
    ("0.002618", "M17", "docs/08_residual_push（ZF 模型值）", "2026-11-30T23:42:42", "ZF_model"),
    ("0.1429", "M17", "docs/07_post_falsification_fill（相位相干 R）", "2026-11-30T18:12:56", "R_obs"),
    ("0.1559", "M17", "docs/07_post_falsification_fill（R null sd）", "2026-11-30T18:12:56", "R null sd"),
    ("0.1807", "M17", "docs/07_post_falsification_fill（R null mean）", "2026-11-30T18:12:56", "R null mean"),
    ("0.4043", "M17", "docs/07_post_falsification_fill（F_lad q95）", "2026-11-30T18:12:56", "F_lad q95"),
    ("0.3250", "M17", "docs/07_post_falsification_fill（F_lad null mean）", "2026-11-30T18:12:56", "F_lad null mean"),
    ("0.3146", "M17", "docs/09_invariant_basis_and_na7（幾何下限）", "2026-12-01T00:43:56", "ρ_W 幾何下限"),
    ("0.8413", "M17", "docs/09_invariant_basis_and_na7（null floor）", "2026-12-01T00:43:56", "ρ_W null floor"),
    ("-1.2529613424070876", "M17", "docs/10_na8_na9（U_odd z）", "2026-12-01T01:27:18", "U_odd 之 z"),
    ("0.015549468179893118", "M17", "docs/10_na8_na9（U_odd 觀測）", "2026-12-01T01:27:18", "U_odd_obs"),
    ("0.0998381240306695", "M17", "docs/10_na8_na9（U_odd null mean）", "2026-12-01T01:27:18", "U_odd null mean"),
    ("0.0672715533975277", "M17", "docs/10_na8_na9（U_odd null sd）", "2026-12-01T01:27:18", "U_odd null sd"),
    ("0.928623", "M17", "docs/10_na8_na9（T_ring 對 2π/H₀）", "2026-12-01T01:27:18", "時間扇區比值（已被 M6 判為 π/44 投影）"),
    ("1.0287", "M17", "docs/11_t3_debias（null mean）", "2026-12-01T01:48:09", "ℓ=44 帶 null mean"),
    ("0.0724", "M17", "docs/11_t3_debias（null sd）", "2026-12-01T01:48:09", "ℓ=44 帶 null sd"),
    # ── M28（12-03 交付） ────────────────────────────────────────
    ("0.2404452", "M28", "docs/07（σ 結構係數，以 M₀³ 為單位）", "2026-12-03T00:30:52", "壁張力結構係數（通道已判死、量作廢）"),
    ("17.3496", "M28", "docs/07（σ^{1/3}，MeV）", "2026-12-03T00:30:52", "壁張力立方根"),
    ("3.0685e-39", "M28", "docs/11（弦 Gμ）", "2026-12-03T00:34:19", "弦張力 Gμ（與本 M 實算 3.06848e−39 相符）"),
    # ── M6（12-03 交付） ────────────────────────────────────────
    ("0.9286001670", "M6", "docs/25 §4（1 − π/44 之值）", "2026-12-03T00:39:06", "H₀/ω_ring 恆等式右邊"),
    ("0.9286001724", "M6", "docs/25 §4（實算比值）", "2026-12-03T00:39:06", "H₀/ω_ring 實算值"),
    ("-7.57468e-5", "M28", "docs/11（Ω_Λ 兩值之**相對**差）", "2026-12-03T03:03:43", "Ω_Λ 兩值相對差"),
    # ── M28 層級更正（2026-12-03T18:55，其 docs/12；舊層值作廢）─────────
    ("2518744.924", "M28", "docs/12（σ 新層，MeV³）", "2026-12-03T18:55:02", "壁張力 σ（新層；舊 5222.42 作廢）"),
    ("115.9655", "M28", "docs/12（σ 新層，以 M₀³ 為單位）", "2026-12-03T18:55:02", "σ 新層之 M₀³ 表示"),
    ("2.500478", "M28", "docs/12（ξ 新層，fm）", "2026-12-03T18:55:02", "弦核 ξ（新層；本 M 已自核 ln 恆等式）"),
    ("300809.7275", "M28", "docs/12（2πv² 新層，MeV²）", "2026-12-03T18:55:02", "2πv²（新層）"),
    ("1.9287e-37", "M28", "docs/12（Gμ 新層）", "2026-12-03T18:55:02", "弦張力 Gμ（新層）"),
    ("95.569832", "M28", "docs/12（ln(L_ring/ξ) 新層）", "2026-12-03T18:55:02", "新層之 ln(L_ring/ξ)"),
    ("85.405938", "M28", "docs/12（ln(1Mpc/ξ) 新層）", "2026-12-03T18:55:02", "新層之 ln(1Mpc/ξ)"),
    ("30.71", "M28", "docs/12（Gμ 對 1e−6 之量級差）", "2026-12-03T18:55:02", "其參考係 1e−6；對 1e−7 為 29.71"),
    ("85.6490", "M28", "docs/11（其舊報 ln(1Mpc/ξ)，作廢）", "2026-12-03T01:18:05", "舊層之 ln(1Mpc/ξ)（10× MPC 錯）"),
    ("83.346415", "M28", "docs/12（其報「層 C」ln(1Mpc/ξ)）", "2026-12-03T18:55:02", "層 C 之 ln（其值；本 M 實算 83.3464192）"),
    ("10.163894", "M28", "docs/12（其報 ln(L_ring/1Mpc)）", "2026-12-03T18:55:02", "其值；本 M 實算 10.1638977（差 4e−6 屬其 L_ring 精度）"),
    ("78.9157047912", "M28", "docs/14（裁定 R2：Layer D = √8·M₀）", "2026-12-04T02:53:09", "層 D 現行值；本 M scripts/27 V13 逐位核（容差 1e−9）"),
    ("147.438568", "M6", "docs/28_handoff_round2（Q1：r_d = πR_world/88）", "2026-12-04T02:53:09", "其 r_d（不含投影）＝ −0.231% vs eBOSS；本 M 只記錄不依賴"),
    ("0.928623046", "M6", "docs/28_handoff_round2（其 Q① 觀測比值）", "2026-12-04T02:53:09", "其反解值 vs 1−π/44 = 0.928600167（rel 2.29e−5）⟹ 其自判『非一般公式』之依據"),
    ("0.9997876", "M6", "docs/30_t4_route_nogo（偶階候選）", "2026-12-10T02:34:47", "其 rel 7.12e−2 vs 觀測值；本 M scripts/34 T4 核同"),
    ("0.0119", "M6", "docs/30_t4_route_nogo（面積比幾何偏離）", "2026-12-10T02:34:47", "1.0/0.0119 = 84.03×（本 M scripts/34 T3 核同）"),
    ("0.002975", "M6", "docs/30_t4_route_nogo（弦/弧 |r−1|/Δθ）", "2026-12-10T02:34:47", "所需係數比 336.13×"),
    ("0.00595", "M6", "docs/30_t4_route_nogo（內接多邊形）", "2026-12-10T02:34:47", "所需係數比 168.07×"),
    ("3.0857e38", "M28", "docs/12（其自述錯誤之 FM_PER_MPC）", "2026-12-03T18:55:02", "其舊常數（大 10×），只作事故記錄"),
    # ── M16（12-03 交付） ────────────────────────────────────────
    ("0.005096", "M16", "docs/16（N=88 λ₁；本 M 實算 0.005095771）", "2026-12-03T01:47:32", "環梯度 λ₁（正確）"),
    ("0.038060", "M16", "docs/16（N=16 λ₁；本 M 判為 sin² 而非 4sin²）", "2026-12-03T01:47:32", "環梯度 λ₁（N=16，已核為 4 倍誤）"),
    # ── M22 自身早期一次性診斷（register handoff 交付，非 data 落盤） ──
    ("0.30068", "M22", "docs/04 §六（f_obs，N=50 一次性）", "2026-11-20T11:09:13", "f 之一次性診斷（非權威）"),
    ("0.39507", "M22", "docs/04 §六（null mean，N=50）", "2026-11-20T11:09:13", "f null mean（一次性）"),
    ("0.06623", "M22", "docs/04 §六（null sd，N=50）", "2026-11-20T11:09:13", "f null sd（一次性）"),
    ("0.40102", "M22", "docs/04 §六（q95，N=50）", "2026-11-20T11:09:13", "f q95（一次性）"),
]

out = {"_kind": "cross-record-quotes", "rederived": False,
       "note": "本檔只登記引述值，供 trace_sweep 溯源；禁作本 M 判據。本 M 判據一律用 scripts/13／26／27／28／29 之產物。",
       "count": len(Q),
       "quotes": [{"value": v, "source_pid": p, "source_ref": s, "register_ts": t,
                   "semantics": m, "rederived": False} for v, p, s, t, m in Q]}

ck("Q-非空", len(Q) >= 25, f"登記 {len(Q)} 條引述值")
ck("Q-欄齊", all(all(k in q for k in ("value", "source_pid", "source_ref", "register_ts", "rederived"))
                for q in out["quotes"]), "每條皆有 value／source_pid／source_ref／register_ts／rederived")
ck("Q-非重算", all(q["rederived"] is False for q in out["quotes"]),
   "全部 rederived = False（引述，非本 M 重算）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
out["n_pass"] = npass
out["n_fail"] = len(CHECKS) - npass
out["n_total"] = len(CHECKS)
out["checks"] = [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS]

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f"\n=== scripts/30：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
print(f"產物 {OUT}（{len(Q)} 條）")
sys.exit(0 if npass == len(CHECKS) else 1)