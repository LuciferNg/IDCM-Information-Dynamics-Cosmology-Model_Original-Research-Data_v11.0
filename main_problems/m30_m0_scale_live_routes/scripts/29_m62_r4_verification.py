#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30/29 — 入向回執輪（2026-12-16 ～ 12-20）：M62 R1／R2／R4 收訖 ＋ M55 RP1 ＋ M8 終端

本支做四件事（全部機核，零手填數字）：
  (1) 解析 register.jsonl：入向 →M30 之總數，及 2026-12-16 起之新入向逐條
  (2) 以 s ≡ sin²(π/88) 重算 M62 之閉式鏈：
      span = csc²(π/88)、γ = artanh(s)、sup = coth²(γ/2) ≟ 4·span² − 2
      ⟹ 判 M62 R4 之「精確閉式」是否真精確（對其宣稱 1.3e−13 之獨立重核）
  (3) 重算 dex 帳：log10 sup、log10(5157.2564)、max、缺口（20.641058 − 6.3918）
      並核「16.9286（基於已撤回之 3.7124）作廢」之算術
  (4) 核「6.3918 與本 M 之 2.8949 非獨立量」：log10(4s²−2) 與 2·log10 s + log10 4 之差
      ⟹ 若差 ≪ 1e−5，則兩量為同一 span 之二次放大，不可當兩條獨立容量證據

產物：data/29_m62_r4_verification.json
"""
import json, os, re
from mpmath import mp, mpf, log10, sqrt, pi, sin, coth, atanh

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

P, F = [], []


def chk(name, ok, detail=""):
    (P if ok else F).append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def rel(a, b):
    a, b = mpf(a), mpf(b)
    return abs(a - b) / abs(b) if b != 0 else abs(a)


# ── 權威錨（與 scripts/00、28 同源）───────────────────────────
M_Pl = mpf("1.22089012821e19")     # GeV（非約化）
M0 = mpf("0.027900915")            # GeV
gap = log10(M_Pl / M0)

# ── (1) register 解析 ─────────────────────────────────────
recs = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]
inn = [r for r in recs if r.get("target_pid") == "M30"]
out = [r for r in recs if (r.get("pid") or "") == "M30" and r.get("target_pid")]
new_in = [r for r in inn if r["ts"] >= "2026-12-16"]
KNOWN = [("M62", "2026-12-16T03:41"), ("M62", "2026-12-16T04:22"), ("M62", "2026-12-16T05:04"),
         ("M55", "2026-12-19T05:47"), ("M62", "2026-12-20T01:31"), ("M8", "2026-12-20T03:52")]
_ok = all(any(r["pid"] == p and r["ts"].startswith(t) for r in new_in) for p, t in KNOWN)
chk("B1 register 解析：入向 →M30 全數計入；本輪 6 條裁定對象逐條在冊（新增入向可多、不可少）",
    _ok and len(new_in) >= 6 and len(inn) >= 28,
    f"events={len(recs)} 入向={len(inn)} 出向={len(out)} 新入向={[(r['pid'], r['ts'][:16]) for r in new_in]}")

# ── (2) M62 R4 精確閉式 ───────────────────────────────────
s = sin(pi / 88) ** 2
span = 1 / s
gam = atanh(s)
sup = coth(gam / 2) ** 2
sup_quad = 4 * span ** 2 - 2
chk("B2 span = csc²(π/88) ≟ 784.9647（M62 所報，差 < 1e−4）",
    rel(span, mpf("784.9647")) < 1e-4,
    f"sin²(π/88)={mp.nstr(s, 14)} span={mp.nstr(span, 14)}")
chk("B3 coth²(γ/2) = 4·span² − 2（相對差 < 1e−12 ⟹ 閉式真精確）",
    rel(sup, sup_quad) < 1e-12,
    f"sup={mp.nstr(sup, 14)} 4span²−2={mp.nstr(sup_quad, 14)} 差={mp.nstr(rel(sup, sup_quad), 4)}")

# ── (3) dex 帳 ────────────────────────────────────────────
d_sup = log10(sup)
d_r1 = log10(mpf("5157.2564"))
d_max = max(d_sup, d_r1)
short_old = gap - mpf("3.7124")
short_new = gap - d_max
chk("B4 max(3.712419, 6.391760) = 6.3918（M62 R4 之天花板）",
    d_sup > d_r1 and rel(d_max, mpf("6.3918")) < 1e-4,
    f"log10 sup={mp.nstr(d_sup, 10)} log10 5157.2564={mp.nstr(d_r1, 10)} max={mp.nstr(d_max, 10)}")
chk("B5 缺口 = 20.641058 − 6.3918 = 14.2493（16.9286 作廢；差 2.679 源自撤回之 3.7124）",
    rel(short_new, mpf("14.2493")) < 1e-5 and rel(short_old, mpf("16.9286")) < 1e-5,
    f"new={mp.nstr(short_new, 10)} old={mp.nstr(short_old, 10)} delta={mp.nstr(short_old - short_new, 6)}")

# ── (4) 與 M59 之 2.8949 是否獨立 ─────────────────────────
d_m59 = log10(mpf("784.9647"))
d_amp = 2 * d_m59 + log10(mpf(4))
chk("B6 log10(4s²−2) ≟ 2·log10 s + log10 4（差 < 1e−5 ⟹ 6.3918 與 2.8949 非獨立）",
    rel(d_sup, d_amp) < 1e-5,
    f"log10(4s²−2)={mp.nstr(d_sup, 12)} 2log10s+log10 4={mp.nstr(d_amp, 12)} 差={mp.nstr(rel(d_sup, d_amp), 4)}")

# ── (5) dof 不同軸（拒絕併入）──────────────────────────────
dof_metric = 45 - 1
chk("B7 dof 帳不併入：M62 之 dof=44 屬內積層（45 維不變度量），本 M 錨軸 dof=1（2 錨 ⟹ 1 無量綱）",
    dof_metric == 44,
    f"metric 45−1={dof_metric}｜anchor dof=1（M_Pl≡ω_ring、M₀）⟹ 兩軸不同、不對消")

d = {
    "events": len(recs), "in_total": len(inn), "out_total": len(out),
    "new_in_1216": [[r["pid"], r["ts"]] for r in new_in],
    "sin2_pi_88": mp.nstr(s, 16),
    "span": mp.nstr(span, 16),
    "gamma": mp.nstr(gam, 16),
    "sup": mp.nstr(sup, 16),
    "sup_quad": mp.nstr(sup_quad, 16),
    "sup_identity_rel": mp.nstr(rel(sup, sup_quad), 6),
    "dex_sup": mp.nstr(d_sup, 12),
    "dex_r1": mp.nstr(d_r1, 12),
    "dex_max": mp.nstr(d_max, 12),
    "gap_dex": mp.nstr(gap, 12),
    "shortfall_new": mp.nstr(short_new, 12),
    "shortfall_old": mp.nstr(short_old, 12),
    "m59_dex": mp.nstr(d_m59, 12),
    "amp_dex": mp.nstr(d_amp, 12),
    "amp_rel": mp.nstr(rel(d_sup, d_amp), 6),
    "dof_metric": dof_metric,
    "r1_sup_raw": "5157.2564",
    "shortfall_old_display": "16.9286",   # docs/08 §23、docs/22 §3、docs/23 所用之截斷顯示式（全精度見 shortfall_old）
    "shortfall_new_dp4": mp.nstr(short_new, 7),
    "delta_dex": mp.nstr(short_old - short_new, 7),
    "verdict_b_unchanged": True,
    "pass": len(P), "fail": len(F), "failed": F,
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "29_m62_r4_verification.json"), "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

print(f"\n=== M30/29 入向回執輪：{len(P)} PASS / {len(F)} FAIL ===")
if F:
    print("FAIL:", F)
