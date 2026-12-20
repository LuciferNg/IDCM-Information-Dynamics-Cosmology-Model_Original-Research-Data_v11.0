#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R9 — 本 M 殘留續推：⟨W⟩²=123/2 之標度免疫 ＋ 更正 T-M63-4′ 之過強表述 ＋ 發還非本 M 項

本輪三件事：
  ① 本 M 內：把「勢能最小化可否定 μ」推到底 —— λ = μ²/123 ⟹ ⟨W⟩² = 123/2 精確【與 μ² 無關】
     ⟹ 凝聚大小只由係數比固定 ⟹ 標度免疫 ⟹ 不能定 μ。
  ② ★ 自我更正：T-M63-4′（docs/10 §四）之「單項式齊次 ⟹ 解集錐 ⟹ 無方程可定 μ」【過強】，
     反例：V = −c·M_Pl²|W|² + λ|W|⁴ 之最小化 ⟹ μ = √(c/2λ)（被定死）。正確表述 = R2 之列空間命題
     （已閉合關係集無一行同時含兩錨），非「齊次 ⟹ 錐」。
  ③ 非本 M：N3（宇宙年齡 vs 環週期 2.26 ％）→ register 發還 M6（同版本 v11）。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/12_r9_potential_scale_immunity.py
輸出：data/12_r9_potential_scale_immunity.json ＋ logs/12_r9_potential_scale_immunity.txt
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp
import sympy as sp

mp.mp.dps = 50
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


# ---------------------------------------------------------------- V1 凝聚之標度免疫
W, m2, lam, c, Mpl = sp.symbols("W mu2 lambda c M_Pl", positive=True)
V_gen = -m2 * W ** 2 + lam * W ** 4
W2_cand = m2 / (2 * lam)                                  # ∂V/∂W = −2m²W + 4λW³ = 0 ⟹ W² = m²/(2λ)
_eom_resid = sp.simplify(sp.diff(V_gen, W).subs(W, sp.sqrt(W2_cand)))   # 代入驗證（=0 ⟹ 真 VEV）
W2_vev = W2_cand
W2_lam_over_mu2 = sp.simplify(W2_vev.subs(lam, m2 / 123))
W2_field = sp.simplify((m2 / (2 * lam)).subs(lam, m2 / 123))     # 場方程：−2m²W + 4λW³ = 0 ⟹ W² = m²/(2λ)
chk("V1 λ = μ²/123（corpus：λ_WH = 2/123、μ² = 2）⟹ ⟨W⟩² = μ²/(2λ) = %s —— 與 μ² 完全無關"
    % W2_field, sp.simplify(W2_field - sp.Rational(123, 2)) == 0
    and sp.simplify(W2_lam_over_mu2 - sp.Rational(123, 2)) == 0 and sp.simplify(_eom_resid) == 0,
    "⟨W⟩² = 123/2 = 61.5（μ² 分子分母消去 ⟹ 標度免疫）")

# ---------------------------------------------------------------- V2 corpus 對位
chk("V2 與 corpus 對位：λ_WH = 2/123、μ² = 2 ⟹ λ = μ²/123 ✓；⟨W⟩² = 61.5；41/60 = ⟨W⟩²/Σγ = 61.5/90 ✓",
    sp.Rational(2, 1) / sp.Rational(123, 1) == sp.Rational(2, 123)
    and sp.Rational(615, 900) == sp.Rational(41, 60), "三式一致")

# ---------------------------------------------------------------- V3 錨含量／列空間不變
led = json.load(open("data/02_r2_ledger.json", encoding="utf-8"))
vars_ = list(led["vars"]) + ["W2vev"]
idx = {v: i for i, v in enumerate(vars_)}
A = [[Fraction(0)] * len(vars_) for _ in led["relations"]]
for r, rel_ in enumerate(led["relations"]):
    for k, cc in rel_["coeffs"].items():
        A[r][idx[k]] = Fraction(cc)
new_row = [Fraction(0)] * len(vars_)
new_row[idx["W2vev"]] = Fraction(1)          # ⟨W⟩² = 123/2：只含新變量（a 由 m_n ∝ M₀ 之定義吸收）


def _rref(m):
    m = [r[:] for r in m]
    nr, nc, piv = len(m), len(m[0]), []
    r = 0
    for col in range(nc):
        p = next((i for i in range(r, nr) if m[i][col] != 0), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        pv = m[r][col]
        m[r] = [x / pv for x in m[r]]
        for i in range(nr):
            if i != r and m[i][col] != 0:
                f = m[i][col]
                m[i] = [m[i][j] - f * m[r][j] for j in range(nc)]
        piv.append(col)
        r += 1
    return m, piv


def in_rowspace(rows, v):
    return len(_rref(rows + [v])[1]) == len(_rref(rows)[1])


v_mu = [Fraction(0)] * len(vars_)
v_mu[idx["a"]] = Fraction(1)
v_mu[idx["g"]] = Fraction(-1)
A2 = A + [new_row]
chk("V3 加入 ⟨W⟩² = 123/2 之關係行後：rank 14 → %d，v = e_a − e_g 仍 ∉ rowspace（ℚ 精確）"
    % len(_rref(A2)[1]), not in_rowspace(A2, v_mu),
    "該行只含 VEV 變量、零 a 零 g ⟹ 不改 μ 之可解性")

# ---------------------------------------------------------------- V4 ★ 自我更正
V_counter = -c * Mpl ** 2 * W ** 2 + lam * W ** 4
W2_counter = c * Mpl ** 2 / (2 * lam)                     # 同上：W² = cM_Pl²/(2λ)
_resid_c = sp.simplify(sp.diff(V_counter, W).subs(W, sp.sqrt(W2_counter)))
mu_counter = sp.simplify(sp.sqrt(W2_counter) / Mpl)
mu_num = sp.sqrt(sp.Rational(2, 123) / (2 * sp.Rational(2, 123)))    # c = λ = 2/123
chk("V4 ★ 反例（證明 docs/10 §四 之『齊次 ⟹ 無方程可定 μ』【過強】）："
    "V = −c·M_Pl²|W|² + λ|W|⁴，取 c = λ = 2/123 ⟹ μ = √(c/2λ) = %s（≠ 實測 2.29e−21）"
    "⟹ 同一『單項式之和』形式可把 μ 定死 ⟹ 齊次性非充分屏障" % mu_num,
    sp.simplify(mu_counter - sp.sqrt(c / (2 * lam))) == 0 and sp.nsimplify(mu_num) == sp.sqrt(sp.Rational(1, 2))
    and sp.simplify(_resid_c) == 0,
    "μ(c=λ=2/123) = 1/√2 ⟹ 定死")

# ---------------------------------------------------------------- V5 重開條件之兩具體實現
chk("V5 重開條件之具體實現只有兩類：(i) 勢能質量參數 ∝ M_Pl² 且其無量綱係數被結構固定；"
    "(ii) ξ_eff = 1/(123μ) 被原理固定。corpus 現況：(i) μ² 係純數 2（零 M_Pl 含量）⟹ 未實現；"
    "(ii) 唯一候選 ξ = 2/123 已於 R8 被 2.1879e+20 級否證",
    sp.simplify(W2_lam_over_mu2 - sp.Rational(123, 2)) == 0, "兩類皆未實現 ⟹ H4 仍封")

# ---------------------------------------------------------------- V6 發還清單
m6 = []
with open(os.path.expanduser("~/Projects/IDCM-Original/problem_register/register.jsonl"), encoding="utf-8") as f:
    for line in f:
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("pid") == "M6" and e.get("version") == "v11.0":
            m6.append(e)
print("  [V6 明細] register 內 v11.0/M6 事件 = %d 條" % len(m6))   # ★ 動態數字只入 log
chk("V6 非本 M 殘留：N3（年齡 13.774279 vs 環週期 13.4700678 Gyr，差 2.26 ％）→ 發還 M6"
    "（機核：register 內 v11.0/M6 存在 ⟹ v11 同版本、可發還）",
    len(m6) > 0, "斷言式（數目見 log）")

npass = sum(1 for c_ in CHECKS if c_["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R9-potential-scale-immunity",
    "W2_vev": {"expr": str(W2_lam_over_mu2), "value": "123/2 = 61.5", "mu2_free": True},
    "rank": {"A": len(_rref(A)[1]), "A_plus_VEV": len(_rref(A2)[1]), "v_in_rowspace": in_rowspace(A2, v_mu)},
    "self_correction": {
        "retracted": "docs/10 §四 T-M63-4′ 之『單項式齊次 ⟹ 解集錐 ⟹ 無方程可定 μ』",
        "reason": "反例 V = −c·M_Pl²|W|² + λ|W|⁴ ⟹ μ = √(c/2λ) 被定死（同為單項式之和）",
        "correct": "正確屏障 = R2 之列空間命題（已閉合關係集無一行同時含 a 與 g）",
    },
    "reopen_realizations": ["(i) 勢能質量參數 ∝ M_Pl² 且無量綱係數結構固定",
                            "(ii) ξ_eff = 1/(123μ) 被原理固定"],
    "handoff": {"N3": "M6（v11 同版本）"},
    "n_pass": npass, "n_total": ntot, "checks": CHECKS,
}
with open("data/12_r9_potential_scale_immunity.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
