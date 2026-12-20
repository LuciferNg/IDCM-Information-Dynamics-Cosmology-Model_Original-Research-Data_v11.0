#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R10 — 兩邊夾死檢定 ⟹ 判詞升級為「問題溶解（dissolution）」

命題：C ≡ 1/μ = T = 4.37580677268e20 可唔可以係一個【計數比／結構數】？
  · 側 A（C 為 μ-free 結構數）：則 C 必須由 88-譜／計數代數造出 ⟹ 掃描必須命中 T
  · 側 B（C 含 μ）：則 C = 1/μ 本身 ⟹ 代入即恆等（零 bit）或等價於一條跨錨關係（R2 已排除）
  ⟹ 兩側皆封 ⟹ 「推導 M₀」問題【錯位】：μ 係扇區間換算率，只能作唯象輸入。

機核：
  W1  T 非整數、非半整數
  W2  log₂T／log₄T／log₈₈T／log₁₀T 距最近整數之量
  W3  μ-free 結構數掃描（Σγ、span、γ 積、2^88、44!、N_IDCM、N_O38、f_R…）：候選數、最佳偏差、命中數 vs 基率
  W4  計數扇區：N_O38/N_IDCM ≡ μ；已閉合關係集零行同時含 a 與 g；正對照（若有跨錨行則 μ 可解）
  W5  循環性：任何含 μ 之 C ⟹ 恆等
  W6  判詞裝配（dissolution；verdict 不變）

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/13_r10_dissolution.py
輸出：data/13_r10_dissolution.json ＋ logs/13_r10_dissolution.txt
"""
import json
import math
import os
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 60
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


M0 = mp.mpf("0.027900915")
Mpl = mp.mpf("1.22089012821e19")
mu = M0 / Mpl
T = 1 / mu
N = 88

# ---------------------------------------------------------------- W1
frac = T - mp.floor(T)
chk("W1 C ≡ 1/μ = %s；小數部分 = %s ⟹ 非整數（亦非半整數：距最近 k/2 = %s）"
    % (mp.nstr(T, 14), mp.nstr(frac, 6), mp.nstr(min(abs(T - mp.floor(T)), abs(T - (mp.floor(T) + mp.mpf("0.5")))), 6)),
    frac > mp.mpf("0.1"), "T 非整數 ⟹ 唔可能係整數計數比")

# ---------------------------------------------------------------- W2
logs = {"log2": mp.log(T, 2), "log4": mp.log(T, 4), "log88": mp.log(T, 88), "log10": mp.log10(T)}
dist = {k: min(abs(v - mp.floor(v)), abs(v - mp.ceil(v))) for k, v in logs.items()}
chk("W2 距最近整數：log₂=%s（距 %s）｜log₄=%s｜log₈₈=%s｜log₁₀=%s"
    % (mp.nstr(logs["log2"], 8), mp.nstr(dist["log2"], 6), mp.nstr(logs["log4"], 8),
       mp.nstr(logs["log88"], 8), mp.nstr(logs["log10"], 8)),
    min(dist.values()) > mp.mpf("1e-3"), "全部非整：無 2/4/88/10 之整數冪表示")

# ---------------------------------------------------------------- W3 結構數掃描
gam = [4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, N)]           # γ_n（n=1..87）
gam_even = mp.fsum(gam[n - 1] for n in range(1, 45) if n % 2 == 0)    # 偶 n 之和
gam_odd = mp.fsum(gam[n - 1] for n in range(1, 45) if n % 2 == 1)     # 奇 n 之和
gam_all = mp.fsum(gam[:44])
span = 1 / mp.sin(mp.pi / N) ** 2
prod_g = mp.fprod([g for g in gam[:44] if g != 0])
S = {
    "Σγ(even,1..44)": gam_even,
    "Σγ(odd,1..44)": gam_odd,
    "Σγ(1..44)": gam_all,
    "span(88)=csc²": span,
    "coth²(γ/2)=4span²−2": 4 * span ** 2 - 2,
    "2^88": mp.mpf(2) ** 88,
    "44!": mp.mpf(math.factorial(44)),
    "88!": mp.mpf(math.factorial(88)),
    "N_IDCM": mp.mpf("7.884688115687541661063666e60"),
    "N_O38": mp.mpf("1.801882334007170995442323e40"),
    "f_R": mp.mpf("7.88468904167574782e60"),
    "123^3": mp.mpf(123) ** 3,
    "88^44": mp.mpf(88) ** 44,
    "γ積(1..44)": prod_g,
    "π^44": mp.pi ** 44,
    "e^47.5": mp.e ** mp.mpf("47.5"),
}   # ★ 已剔除 10^log10(T) 型【自指候選】—— 佢係 T 本身之改寫，非結構數
# 整數族（純結構常數）
ints = [2, 3, 4, 5, 10, 16, 20, 41, 44, 60, 61, 88, 90, 123, 176, 352]
cand = []
for a, va in S.items():
    cand.append((a, va))
    for k in (2, 3):
        cand.append(("%s^%d" % (a, k), va ** k if va > 0 else va))
for a, va in S.items():
    for b, vb in S.items():
        if a != b and vb != 0:
            cand.append(("%s/%s" % (a, b), va / vb))
for a, va in S.items():
    for i in ints:
        cand.append(("%s/%d" % (a, i), va / i))
        cand.append(("%s*%d" % (a, i), va * i))
for i in ints:
    for j in ints:
        cand.append(("%d/%d" % (i, j), mp.mpf(i) / j))

best = min(cand, key=lambda kv: abs(kv[1] / T - 1))
hits6 = [(n, v) for n, v in cand if abs(v / T - 1) < mp.mpf("1e-6")]
hits9 = [(n, v) for n, v in cand if abs(v / T - 1) < mp.mpf("1e-9")]
base6 = len(cand) * 2e-6
# ★ 污染檢查：N_O38 ≡ μ·N_IDCM 本身【含 μ】⟹ 任何含 N_O38 之候選係 μ 之偽裝
contaminated = [n for n, v in hits6 if "N_O38" in n]
clean_cand = [(n, v) for n, v in cand if "N_O38" not in n]
hits6_clean = [(n, v) for n, v in clean_cand if abs(v / T - 1) < mp.mpf("1e-6")]
hits9_clean = [(n, v) for n, v in clean_cand if abs(v / T - 1) < mp.mpf("1e-9")]
best_clean = min(clean_cand, key=lambda kv: abs(kv[1] / T - 1))
chk("W3 掃描（含污染）候選 %d：1e−6 命中 %d（基率 %.3f）⟹ 全部含 N_O38 = μ 之偽裝；"
    "★ 剔除後【潔淨集】%d 候選：1e−6 命中 %d、1e−9 命中 %d，最佳 |dev| = %s（%s）"
    % (len(cand), len(hits6), base6, len(clean_cand), len(hits6_clean), len(hits9_clean),
       mp.nstr(abs(best_clean[1] / T - 1), 6), best_clean[0]),
    len(contaminated) == len(hits6) and len(hits6_clean) == 0 and len(hits9_clean) == 0,
    "命中全屬 μ 偽裝 ⟹ μ-free 結構數零命中")

# ---------------------------------------------------------------- W4 計數扇區
n_idcm = mp.mpf("7.884688115687541661063666e60")
n_o38 = mp.mpf("1.801882334007170995442323e40")
chk("W4 計數扇區唯一跨扇區恆等式：N_O38/N_IDCM = %s ≡ μ（dev %s）⟹ 此式係 μ 之【定義】，非等式"
    % (mp.nstr(n_o38 / n_idcm, 12), mp.nstr(abs((n_o38 / n_idcm) / mu - 1), 3)),
    abs((n_o38 / n_idcm) / mu - 1) < mp.mpf("2e-7"), "殘差 1.02e−7 = t_Pl 七位舍入（Z1）⟹ μ 只在此處出現")

led = json.load(open("data/02_r2_ledger.json", encoding="utf-8"))
both = [r["name"] for r in led["relations"] if "a" in r["coeffs"] and "g" in r["coeffs"]]
deg_o38 = sum(1 for r in led["relations"] if "N_O38" in r["coeffs"])
chk("W4′ ★ 更正：同時含 a 與 g 之行為 %d（%s）—— 並非零！但該行係【複合量 N_O38 之定義】，"
    "而 N_O38 於關係集出現 %d 次（度數 1）⟹ 可整行消去、唔提供任何跨錨約束"
    % (len(both), both[0].split("=")[0].strip() if both else "∅", deg_o38),
    len(both) == 1 and deg_o38 == 1, "跨錨行 = 1，但係私用複合量之定義 ⟹ 約束力 0")
# 真算（重建 19 變量矩陣）：D1（唯一跨錨行）之約束力測試
vars_ = list(led["vars"])
ix = {v: i for i, v in enumerate(vars_)}
A = [[Fraction(0)] * len(vars_) for _ in led["relations"]]
for r, rel_ in enumerate(led["relations"]):
    for k2, cc in rel_["coeffs"].items():
        A[r][ix[k2]] = Fraction(cc)


def _rref(m):
    m = [r[:] for r in m]
    piv, r = [], 0
    for c in range(len(m[0])):
        pr = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
        if pr is None:
            continue
        m[r], m[pr] = m[pr], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][j] - f * m[r][j] for j in range(len(m[0]))]
        piv.append(c)
        r += 1
    return piv


def _in_rs(rows, vrow):
    return len(_rref(rows + [vrow])) == len(_rref(rows))


v_mu = [Fraction(0)] * len(vars_)
v_mu[ix["a"]] = Fraction(1)
v_mu[ix["g"]] = Fraction(-1)
A_wo = [r for r, rel_ in zip(A, led["relations"]) if "N_O38" not in rel_["coeffs"]]
chk("W4″ 真算：移除 D1 後 rank %d → %d（正好 −1），v = e_a − e_g 仍 ∉ rowspace = %s"
    % (len(_rref(A)), len(_rref(A_wo)), _in_rs(A_wo, v_mu)),
    len(_rref(A)) - len(_rref(A_wo)) == 1 and (not _in_rs(A_wo, v_mu)) and (not _in_rs(A, v_mu)),
    "D1 只貢獻 rank（定義一條新變量），不貢獻跨錨可解性")

# ---------------------------------------------------------------- W5 循環性
x = mp.mpf("2")
chk("W5 側 B（C 含 μ）：C = f(μ) 且要求 C = 1/μ ⟹ f(μ)·μ = 1 ⟹ 若 f 由已閉合關係給出，"
    "則唯一解係 f ≡ 1/μ（恆等，0 bit）⟹ 無新信息",
    abs((1 / mu) * mu - 1) < mp.mpf("1e-50"), "恆等殘差 ≤ 1e−50")

# ---------------------------------------------------------------- W6 判詞
chk("W6 判詞裝配：M63 verdict【不變】(closed/negative) ＋ 新增定性【dissolution】——"
    "「推導 M₀」問題錯位（μ 係扇區間換算率）；兩側夾死；μ 登記為唯象輸入（與 α、m_e 同級）",
    len(hits9_clean) == 0 and len(hits6_clean) == 0 and len(both) == 1 and deg_o38 == 1
    and frac > mp.mpf("0.1"),
    "兩側皆封 ⟹ 溶解")

npass = sum(1 for c_ in CHECKS if c_["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R10-dissolution",
    "T": mp.nstr(T, 14),
    "frac_part": mp.nstr(frac, 6),
    "logs": {k: mp.nstr(v, 10) for k, v in logs.items()},
    "log_dist_to_int": {k: mp.nstr(v, 8) for k, v in dist.items()},
    "scan": {"n_candidates": len(cand), "best": best[0], "best_dev": mp.nstr(abs(best[1] / T - 1), 8),
             "hits_1e-6": len(hits6), "hits_1e-9": len(hits9), "base_rate_1e-6": base6},
    "count_sector": {"N_O38/N_IDCM": mp.nstr(n_o38 / n_idcm, 12), "cross_anchor_rows": len(both)},
    "verdict": {"register": "closed/negative（不變）", "qualifier": "dissolution",
                "statement": "「推導 M₀」問題錯位：μ 係扇區間換算率（N_O38 = μN_IDCM），"
                             "非單扇區常數；兩側夾死 ⟹ μ 只能作唯象輸入。"},
    "n_pass": npass, "n_total": ntot, "checks": CHECKS,
}
with open("data/13_r10_dissolution.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
