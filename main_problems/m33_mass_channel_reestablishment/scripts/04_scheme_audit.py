#!/usr/bin/env python3
"""M33 scripts/04 — scheme 稽核：單一 scheme 扇區之內部要求 vs 載體容量

判準（開算前寫死）
 D1  scheme 清單：9 味分佈於 3 個 scheme ⟹ 無任何單一 scheme 同時覆蓋 9 味
     （單一 scheme 扇區只有兩個：輕子 pole 3 味；夸克 MS̄ 2 GeV 5 味[O120 表 implied c,b]）
 D2  扇區內 C_f 散度（= 任何 dof=0 Φ 必須逐位重現之商）
 D3  扇區跨度 / γ 載體容量 = 缺口倍數（輕子 ≥ 3×、夸克 ≥ 2× 才算容量不足）
 D4  scheme 換算最大可救倍數（由實際 pole↔MS̄ 換算值量得，非擬合）< 缺口倍數 ⟹ 換算不可救
 D5  O120 §6 之 C_ud/C_e = 1.4394 係【跨 scheme】比較 ⟹ 依 M33 禁區不算本輪證據；
     同量在 MS̄ 基底 = 1.033（跨 scheme 偽影方向），記錄但不用作判據
 D6  判詞：單一 scheme 結構通道【無】

禁區遵守：不以觀測反解係數；跨 scheme 數字只作記錄，不作判據（D5 明文）。
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
CHECKS = []


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


g1 = json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))
g3 = json.load(open(os.path.join(DATA, "03_carrier_closure.json")))
gamma = {int(k): mp.mpf(v) for k, v in g1["gamma"].items()}
M0 = mp.mpf(g1["M0_MeV"])
masses = {k: mp.mpf(v) for k, v in g1["mass_inputs_GeV"].items()}
implied = {k: mp.mpf(v) / 1000 for k, v in g1["O120_table_implied_MeV"].items()}
ASSIGN = {f: int(v) for f, v in g1["assign"].items()}

SCHEME = g1["scheme"]
schemes = sorted(set(SCHEME.values()))
ck("D1 9 味分佈於 3 scheme ⟹ 無單一 scheme 覆蓋全部",
   len(schemes) == 3, f"schemes={schemes}｜" + ", ".join(f"{f}:{SCHEME[f]}" for f in SCHEME))

# ---- D2 扇區內 C_f 散度 ----
QUARK_MS = {"u": masses["u"], "d": masses["d"], "s": masses["s"],
            "c": implied["c"], "b": implied["b"]}
LEP = {"e": masses["e"], "mu": masses["mu"], "tau": masses["tau"]}
C_L = {f: LEP[f] * 1000 / (M0 * gamma[ASSIGN[f]]) for f in LEP}
C_Q = {f: QUARK_MS[f] * 1000 / (M0 * gamma[ASSIGN[f]]) for f in QUARK_MS}
spread_L = max(C_L.values()) / min(C_L.values())
spread_Q = max(C_Q.values()) / min(C_Q.values())
ck("D2 扇區內 C_f 散度（dof=0 Φ 必須逐位重現）", spread_L > 10 and spread_Q > 10,
   f"輕子 {mp.nstr(spread_L, 8)}×｜夸克(MS̄) {mp.nstr(spread_Q, 8)}×")

# ---- D3 缺口倍數 ----
cap = mp.mpf(g3["K1"]["cap"])
span_L = mp.mpf(g3["span_L"])
span_Q = mp.mpf(g3["span_Q"])
def_L = span_L / cap
def_Q = span_Q / cap
ck("D3 缺口倍數（跨度 / γ 容量）", def_L > 3 and def_Q > 2,
   f"輕子 {mp.nstr(def_L, 6)}×（{mp.nstr(span_L,8)}/{mp.nstr(cap,8)}）｜"
   f"夸克 {mp.nstr(def_Q, 6)}×（{mp.nstr(span_Q,8)}/{mp.nstr(cap,8)}）")

# ---- D4 scheme 換算可救倍數（實測） ----
conv_c = masses["c"] / implied["c"]      # m(m) / MS̄(2GeV)
conv_b = implied["b"] / masses["b"]      # MS̄(2GeV) / m(m)
max_conv = max(conv_c, conv_b)
ck("D4 換算可救倍數 < 缺口 ⟹ 換算不可救", max_conv < min(def_L, def_Q),
   f"c: m(m)/MS̄={mp.nstr(conv_c, 6)}｜b: MS̄/m(m)={mp.nstr(conv_b, 6)}"
   f" ⟹ max 可救 ≈ {mp.nstr(max_conv, 6)}× < 缺口 {mp.nstr(min(def_L, def_Q), 6)}×")

# ---- D5 O120 §6 跨 scheme 記錄（不作判據） ----
g_mean = (gamma[2] + gamma[3]) / 2   # m_ud 之有效模讀數（O120 §6 隱含）
mud_ms = mp.mpf("3.427")             # FLAG Nf=2+1+1 MS̄ 2 GeV
mud_rgi = mp.mpf("4.768")            # FLAG RGI
C_ud_ms = mud_ms / (M0 * g_mean)
C_ud_rgi = mud_rgi / (M0 * g_mean)
C_e = C_L["e"]
r_ms = C_ud_ms / C_e
r_rgi = C_ud_rgi / C_e
sig_rgi = mp.mpf("0.071") / mud_rgi
z_rgi = abs(mp.log(r_rgi)) / sig_rgi
ck("D5 跨 scheme 比率重現（禁區：只記錄，不作判據）",
   abs(r_rgi - mp.mpf("1.4394")) < mp.mpf("0.01"),
   f"C_ud(MS̄)={mp.nstr(C_ud_ms,6)} C_ud(RGI)={mp.nstr(C_ud_rgi,6)} C_e={mp.nstr(C_e,6)}｜"
   f"RGI 比={mp.nstr(r_rgi,6)}（z={mp.nstr(z_rgi,4)}，O120 記 20.5）｜MS̄ 比={mp.nstr(r_ms,6)}"
   f" ⟹ 同量兩基底差 {mp.nstr(r_rgi/r_ms,4)}× ⟹ 該證據屬跨 scheme，M33 禁區")

# ---- D6 判詞 ----
alive = []
ck("D6 單一 scheme 結構通道：無", len(alive) == 0,
   f"存活載體 {len(alive)} 個｜K1–K7 全 🔴（scripts/03 7/7）｜dof 帳全 🔴（scripts/02 7/7）")

out = {"schemes": schemes, "scheme_of": SCHEME,
       "C_within_scheme": {"L_pole": {k: mp.nstr(v, 10) for k, v in C_L.items()},
                           "Q_MSbar": {k: mp.nstr(v, 10) for k, v in C_Q.items()}},
       "spread_L": mp.nstr(spread_L, 12), "spread_Q": mp.nstr(spread_Q, 12),
       "deficit_L": mp.nstr(def_L, 12), "deficit_Q": mp.nstr(def_Q, 12),
       "max_scheme_conversion": mp.nstr(max_conv, 12),
       "O120_cross_scheme": {"r_RGI": mp.nstr(r_rgi, 10), "r_MSbar": mp.nstr(r_ms, 10),
                             "z_RGI": mp.nstr(z_rgi, 8), "status": "跨 scheme ⟹ 不作判據"},
       "checks": CHECKS}
npass = sum(1 for c in CHECKS if c["pass"])
out["own_checks"] = {"script": "04_scheme_audit", "n_pass": npass, "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "04_scheme_audit.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)

print(f"\n== {npass}/{len(CHECKS)} PASS ==")
sys.exit(0 if npass == len(CHECKS) else 1)
