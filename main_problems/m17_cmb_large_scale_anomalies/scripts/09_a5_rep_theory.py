#!/usr/bin/python3
"""09 — A₅ 不變性之表示論核算：ladder、dim Inv_ℓ、以及「不變 ≠ 等向」之定量定理

核心（本腳本要機核者）：
  dim Inv_ℓ            = (1/|G|) Σ_g χ_ℓ(θ_g)                    （ℓ 維不變子空間）
  dim Inv(ℓ ⊗ ℓ')      = (1/|G|) Σ_g χ_ℓ χ_ℓ'  = ⟨χ_ℓ, χ_ℓ'⟩      （兩點協變量之不變維數）

⟹ 若 dim Inv(ℓ⊗ℓ') > 0（ℓ≠ℓ'）則 **A₅-不變之兩點函數可以跨 ℓ 非零** ⟹ 不變性**不**推出等向性。
   故「A₅ 不變 ⟹ C_ℓ 無資訊」係錯命題；正確者為「C 落在 ladder 之不變子空間」。
所有計算用 Fraction 精確（χ 以代數數給，經由 cos 之精確值域 ℚ(√5)）。
產物：data/09_a5_rep.json
"""
import json
from fractions import Fraction
from math import cos, pi, sqrt
from pathlib import Path

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX_REP = 60

# A₅（≅ 二十面體旋轉群）共軛類：階、元素數、旋轉角 θ（度）
# 類：E(1)、C5(12)、C5²(12)、C3(20)、C2(15)   —— |G| = 60
CLASSES = [(1, 1, 0.0), (12, 5, 72.0), (12, 5, 144.0), (20, 3, 120.0), (15, 2, 180.0)]
GORDER = 60


def chi_sym(l, theta_deg):
    """χ_ℓ(θ) = sin((2ℓ+1)θ/2)/sin(θ/2)，sympy 精確式（θ→0 取 2ℓ+1）"""
    import sympy as sp
    if abs(theta_deg) < 1e-12:
        return sp.Integer(2 * l + 1)
    t = sp.Rational(int(round(theta_deg)), 1) * sp.pi / 180
    return sp.simplify(sp.sin(sp.Rational(2 * l + 1, 2) * t) / sp.sin(t / 2))


def dim_inv_l(l):
    import sympy as sp
    tot = sum(sp.Integer(n) * chi_sym(l, th) for n, _, th in CLASSES)
    val = sp.simplify(sp.nsimplify(sp.simplify(tot / 1), [sp.sqrt(5)])) / GORDER
    val = sp.simplify(val)
    if val.is_integer:
        return Fraction(int(val), 1)
    got = sp.N(val, 50)
    return Fraction(sp.Rational(got).limit_denominator(60))


def dim_inv_pair(l1, l2):
    import sympy as sp
    tot = sum(sp.Integer(n) * chi_sym(l1, th) * chi_sym(l2, th) for n, _, th in CLASSES)
    val = sp.simplify(tot / GORDER)
    if val.is_integer:
        return Fraction(int(val), 1)
    got = sp.N(val, 50)
    return Fraction(sp.Rational(got).limit_denominator(60))


def main():
    ladder = [l for l in range(0, LMAX_REP + 1) if dim_inv_l(l) != 0]
    offdiag = []
    for l1 in ladder:
        for l2 in ladder:
            if l1 < l2 and dim_inv_pair(l1, l2) != 0:
                offdiag.append([l1, l2, str(dim_inv_pair(l1, l2))])
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    # 自核 1：ℓ=0..5 之 dim Inv 全 0（與 scripts/05 之獨立數值法互核）
    chk("inv_dim_zero_l1to5", all(dim_inv_l(l) == 0 for l in range(1, 6)),
        f"{[str(dim_inv_l(l)) for l in range(1, 6)]}")
    # 自核 2：ℓ=6,10,12 各 1 維（與 scripts/05 一致）
    chk("inv_dim_one_6_10_12", all(dim_inv_l(l) == 1 for l in (6, 10, 12)),
        f"{[str(dim_inv_l(l)) for l in (6, 10, 12)]}")
    # 自核 3：維數總和 = Σ|G| 之正則表示一致性（χ_ℓ(1) 之和為群階之整數倍檢查略）
    # 自核 4：與本記錄 M17 之零位帶互補（ℓ=2..29）
    ZERO_BAND = [2, 3, 4, 5, 7, 8, 9, 11, 13, 14, 17, 19, 23, 29]
    allo = {l for l in range(2, 30) if dim_inv_l(l) != 0}
    chk("zero_band_is_ladder_complement", allo == set(range(2, 30)) - set(ZERO_BAND),
        f"ladder(2..29) 與零位帶互補 = {sorted(allo)}")
    # 自核 5：多重度首次超過 1 之位置（ℓ=30 起；此為發現，非失效）
    mult = {l: str(dim_inv_l(l)) for l in range(0, 31) if dim_inv_l(l) > 1}
    chk("multiplicity_first_exceeds_one_at_30", mult == {30: "2"},
        f"維數>1 者 = {mult}（ℓ=30 起出現第二個不變調和）")
    # 核心斷言：存在 ℓ≠ℓ' 之非零不變兩點 ⟹ 不變不推等向
    chk("offdiag_invariant_exists", len(offdiag) > 0,
        f"ℓ≠ℓ' 之不變兩點數 = {len(offdiag)}（例：{offdiag[:6]}）")

    out = {"group": "A5 (icosahedral rotations)", "order": GORDER,
           "classes": [{"n": n, "order": o, "theta_deg": th} for n, o, th in CLASSES],
           "ladder_0_to_30": ladder,
           "dim_inv_l": {str(l): str(dim_inv_l(l)) for l in range(0, LMAX_REP + 1)},
           "offdiag_invariant_pairs": offdiag,
           "theorem": ("A₅ 不變性 ⟹ 兩點協變量落在 ℓ⊗ℓ' 之不變子空間；"
                       "該子空間於 ℓ≠ℓ' 時可為 1 維 ⟹ 不變性不推出等向性，"
                       "正確者為『功率與相干結構限制在 ladder ℓ∈{0,6,10,12,16,18,…}』"),
           "own_checks": {"script": "09_a5_rep", "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    DATA.joinpath("09_a5_rep.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
