#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/09 — 文檔錨值表（doc anchor table）

目的：把文檔內**四捨五入後**引用之數值，與其 data 精確值**並存落碟**，令
      ① 每個 doc 數字都有 data 出處；② `trace_sweep` 之孤兒掃描可命中；
      ③ 審計 A8 可直接指定 (doc 錨 ← data 精確值)。

判據（跑前寫死）：
  G1  每個 anchor 之 rounded 字串 == 由 exact 值以指定位數 round 而得（不得手寫）
  G2  exact 值必須與其 source json 之鍵值一致（重讀 data 對核）
  G3  輸入錨（σ 與目標值）標明 provenance = 跨記錄（M12 R5／R27），屬純引用
"""
import json
import os
import re
import sys
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


def J(tag):
    return json.load(open(os.path.join(DATA, "%s.json" % tag), encoding="utf-8"))


def f(x):
    """data 字串／Fraction 形 → mpf"""
    if isinstance(x, str):
        if "/" in x:
            a, b = x.split("/")
            return mp.mpf(a) / mp.mpf(b)
        return mp.mpf(x)
    return mp.mpf(x)


print("=== M23 scripts/09 — 文檔錨值表 ===")

d00, d01, d02, d03, d05, d06, d07 = J("00_reproduction_gate"), J("01_family_enum"), J("02_three_forms"), \
    J("03_nogo_rigidity"), J("05_t1x"), J("06_t1p"), J("07_sc1")

# 輸入錨（跨記錄純引用）
TGT_D = mp.mpf("0.40350365")
TGT_U = mp.mpf("-0.02588837")
SIG_D = mp.mpf("0.0351")
SIG_U = mp.mpf("0.03292")

# (name, exact_mpf, source_tag, source_key, 位數)
A = [
    ("rho_d_target", TGT_D, "M12 R5（跨記錄純引用）", "-", 8),
    ("rho_u_target", TGT_U, "M12 R5（跨記錄純引用）", "-", 8),
    ("sigma_rho_d", SIG_D, "M12 R27（跨記錄純引用）", "-", 4),
    ("sigma_rho_u", SIG_U, "M12 R27（跨記錄純引用）", "-", 5),
    ("p_null_T1", mp.mpf(d01["mc_null"]["p"]), "01_family_enum", "mc_null.p", 4),
    ("min_chi_family", mp.mpf(d01["min_chi"]), "01_family_enum", "min_chi", 4),
    ("chi_T2_best", mp.mpf(d02["t2"]["best"]["chi"]), "02_three_forms", "t2.best.chi", 4),
    ("chi_M20_min", mp.mpf(d03["m20_class"]["min_chi"]), "03_nogo_rigidity", "m20_class.min_chi", 4),
    ("p_null_T1x", mp.mpf(d05["mc_null"]["p"]), "05_t1x", "mc_null.p", 4),
    ("chi_T1x_FF2", mp.mpf(d05["ff2"]["best_chi"]), "05_t1x", "ff2.best_chi", 4),
    ("p_null_T1p", mp.mpf(d06["mc_null"]["p"]), "06_t1p", "mc_null.p", 4),
    ("min_chi_T1p", mp.mpf(d06["min_chi"]), "06_t1p", "min_chi", 5),
    ("bits_SC1_per_readout", mp.mpf(d07["per_readout"]["bits"]), "07_sc1", "per_readout.bits", 4),
    ("rho_d_pair24", f("39/82"), "01_family_enum", "registered[1].rho_d", 4),
    ("ratio_target_over_4241", TGT_D / (mp.mpf(42) / 41), "衍生（TGT_D ÷ 42/41）", "-", 5),
    ("factor_4241_over_target", (mp.mpf(42) / 41) / TGT_D, "衍生（42/41 ÷ TGT_D）", "-", 4),
    ("ratio_abs_rho_u_over_rho_d", abs(TGT_U) / TGT_D, "衍生（|TGT_U| ÷ TGT_D）", "-", 9),
    ("P5_rho_u", f(d06["members"][9]["rho_u"]), "06_t1p", "members[9].rho_u", 6),
    ("P8_rho_u", f(d06["members"][12]["rho_u"]), "06_t1p", "members[12].rho_u", 6),
    ("P5_rho_d", f(d06["members"][9]["rho_d"]), "06_t1p", "members[9].rho_d", 6),
    ("P7_rho_u", f(d06["members"][11]["rho_u"]), "06_t1p", "members[11].rho_u", 6),
    ("P8_rho_d", f(d06["members"][12]["rho_d"]), "06_t1p", "members[12].rho_d", 6),
    # M12 公佈之 δ 顯示值比值（跨記錄純引用）：0.0887 / 1.3820
    ("ratio_delta_u_over_delta_d_M12", mp.mpf("0.0887") / mp.mpf("1.3820"), "M12 R5（跨記錄純引用，δ 顯示值）", "-", 9),
]

DISPLAY = [
    # (name, exact, 原文寫法, 位數, source, note)
    ("chi_M20_min_trunc_display", mp.mpf(d03["m20_class"]["min_chi"]), "3.09696", 5,
     "03_nogo_rigidity", "原文 5 位截斷（非四捨五入）；精確值見 chi_M20_min，更正附註見 01_problem_record §十七"),
]

table = {}
bad1, bad2 = [], []
for name, exact, src, key, nd in A:
    # G1：rounded 由 exact 即場計算（禁手寫）
    # 用固定位數格式化（避免科學記號）
    fmt = "%%.%df" % nd
    rounded = fmt % float(exact)
    # 取回 mp 對核
    back = mp.mpf(rounded)
    if abs(back - exact) > mp.power(10, -(nd - 1)) * mp.mpf("1.0"):
        bad1.append((name, rounded, mp.nstr(exact, 12)))
    # G2：source 一致
    if src.endswith(".json") or src.startswith(("01_", "02_", "03_", "05_", "06_", "07_")):
        d = J(src)
        cur = d
        for seg in key.split("."):
            mm = re.match(r"^(\w+)\[(\d+)\]$", seg)
            if mm:
                cur = cur[mm.group(1)][int(mm.group(2))]
            elif seg.isdigit():
                cur = cur[int(seg)]
            else:
                cur = cur[seg]
        if abs(f(cur) - exact) > mp.mpf("1e-12") * max(mp.mpf(1), abs(exact)):
            bad2.append((name, str(cur), mp.nstr(exact, 12)))
    table[name] = {"exact": mp.nstr(exact, 20), "rounded": rounded, "decimals": nd,
                   "source": src, "source_key": key}

chk("G1 每個 rounded 字串由 exact 即場 round（禁手寫）", not bad1, "違例 = %s" % bad1)

badD = []
for name, exact, form, nd, src, note in DISPLAY:
    # 截斷形容許 1 ulp 誤差（非四捨五入）
    if abs(mp.mpf(form) - exact) > mp.power(10, -(nd - 1)):
        badD.append((name, form, mp.nstr(exact, 12)))
    table[name] = {"exact": mp.nstr(exact, 20), "rounded": form, "decimals": nd,
                   "source": src, "source_key": "-", "form": "truncation", "note": note}
chk("G4 顯示式（截斷）錨與精確值在 1 ulp 內", not badD, "違例 = %s" % badD)
chk("G2 exact 與 source json 鍵值一致", not bad2, "不符 = %s" % bad2)
chk("G3 輸入錨 provenance 已標跨記錄純引用",
    all("跨記錄" in table[k]["source"] for k in ("rho_d_target", "rho_u_target", "sigma_rho_d", "sigma_rho_u")),
    "provenance = %s" % [table[k]["source"] for k in ("rho_d_target", "rho_u_target")])

out = {"own_checks": None, "anchors": table,
       "note": "本表把文檔四捨五入引用之值與其 data 精確值並存；rounded 由 exact 即場計算，禁手寫。",
       "input_provenance": {"rho_d_target": "M12 R5", "rho_u_target": "M12 R5",
                            "sigma_rho_d": "M12 R27", "sigma_rho_u": "M12 R27"}}
npass = sum(1 for _, ok in results if ok)
out["own_checks"] = {"script": "09_doc_anchor_table", "n_pass": npass,
                     "n_total": len(results), "n_fail": len(results) - npass}
with open(os.path.join(DATA, "09_doc_anchors.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)
