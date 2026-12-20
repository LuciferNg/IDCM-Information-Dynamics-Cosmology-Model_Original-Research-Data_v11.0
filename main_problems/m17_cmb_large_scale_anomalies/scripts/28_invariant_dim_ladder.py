#!/usr/bin/python3
"""28 — 核 M22「階梯定理」及其推論 C1–C4（入向 2026-12-03 19:15）

M22 主張（docs/28）：m_{ℓ+30} = m_ℓ + 1（ℓ=0..3000 逐值），
  其中 m_ℓ = #{(b,c,d) ≥ 0 : 6b + 10c + 15d = ℓ} − #{… = ℓ − 30}
推論：C1 零位集有限（ℓ≥2 之 m=0 恰 14 個，全 ≤29）；C2 m=1 止於 ℓ=59；
      C3 m_ℓ ≥ 2 ⟺ ℓ ≥ 60；C4 逐餘數 m_{r+30k} = m_r + k。

本支**獨立以精確整數列舉**核之，並與本 M 已有之字符法維數（data/09_a5_rep.json）
及顯式基底秩（data/25_invariant_basis_58.json）三方互印。
產物：data/28_invariant_dim_ladder.json
"""
import json
from pathlib import Path

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 3000
GEN = (6, 10, 15)


def r_counts(lmax):
    """r(ℓ) = #{(b,c,d) ≥ 0 : 6b+10c+15d = ℓ}（精確整數 DP／列舉）"""
    r = [0] * (lmax + 1)
    r[0] = 1
    for g in GEN:
        for l in range(g, lmax + 1):
            r[l] += r[l - g]
    return r


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    r = r_counts(LMAX + 30)
    m = {l: r[l] - (r[l - 30] if l >= 30 else 0) for l in range(LMAX + 1)}

    # ① 與本 M 兩套既有維數互印
    rep = {int(k): int(v) for k, v in json.loads((DATA / "09_a5_rep.json").read_text())["dim_inv_l"].items()}
    bad1 = {l: (m[l], rep[l]) for l in rep if m[l] != rep[l]}
    chk("matches_character_dimensions", not bad1,
        f"ℓ=0..{max(rep)} 之 m_ℓ vs 字符法：不符 = {bad1 if bad1 else '無'}")

    rank25 = {int(k): v for k, v in json.loads((DATA / "25_invariant_basis_58.json").read_text())["rank_by_l"].items()}
    bad2 = {l: (m[l], rank25[l]) for l in rank25 if m[l] != rank25[l]}
    chk("matches_explicit_basis_ranks", not bad2,
        f"ℓ=0..58 之 m_ℓ vs 顯式基底秩：不符 = {bad2 if bad2 else '無'}")

    # ② 階梯恆等
    lad = [l for l in range(LMAX - 29) if m[l + 30] != m[l] + 1]
    chk("ladder_identity", not lad,
        f"m_(ℓ+30) = m_ℓ + 1 於 ℓ=0..{LMAX-30}：反例 {len(lad)} 個")

    # ③ C1
    zeros = [l for l in range(2, 60) if m[l] == 0]
    zeros_beyond = [l for l in range(60, LMAX + 1) if m[l] == 0]
    chk("C1_zero_set_finite", len(zeros) == 14 and not zeros_beyond,
        f"ℓ≥2 之 m=0：{len(zeros)} 個 = {zeros}；ℓ≥60 之 m=0 = {len(zeros_beyond)}")

    # ④ C2：m=1 止於 59
    ones = [l for l in range(LMAX + 1) if m[l] == 1]
    chk("C2_m1_ends_at_59", max(ones) == 59,
        f"m=1 之 ℓ：共 {len(ones)} 個，最大 = {max(ones)}")

    # ⑤ C3：m ≥ 2 ⟺ ℓ ≥ 60 —— 直接找反例
    two_early = [l for l in range(60) if m[l] >= 2]
    # ★ 判據方向：本支係核 M22 之外部主張 ⟹ 有反例即「成功推翻」，故 ok = 有反例
    chk("C3_refuted_by_counterexamples", bool(two_early),
        f"ℓ<60 且 m≥2 之 ℓ = {two_early}（共 {len(two_early)} 個）"
        f" ⟹ C3「m≥2 ⟺ ℓ≥60」{'被推翻' if two_early else '未被推翻'}")

    # ⑥ C4：逐餘數
    bad4 = []
    for rr in range(30):
        k0 = 0
        while rr + 30 * (k0 + 1) <= LMAX:
            k0 += 1
        for k in range(k0 + 1):
            if m[rr + 30 * k] != m[rr] + k:
                bad4.append((rr, k, m[rr + 30 * k], m[rr] + k))
    chk("C4_residue_class_ladder", not bad4, f"逐餘數違例 = {len(bad4)}")

    # ⑦ 補充：m ≥ 2 之正確判準
    first_two = [l for l in range(LMAX + 1) if m[l] >= 2]
    chk("m_ge_2_first_value", first_two[0] == 30,
        f"m ≥ 2 之最小 ℓ = {first_two[0]}；ℓ≤59 中 m≥2 之個數 = {len(two_early)}"
        f"（M22 之 κ₄ 普查亦列 15 個 dim≥2 區間，與此互印）")

    out = {"lmax_checked": LMAX,
           "m_ell_table_head": {str(l): m[l] for l in range(0, 61)},
           "n_m_ge_2_below_60": len(two_early),
           "ells_m_ge_2_below_60": two_early,
           "zero_set_2_to_59": zeros,
           "max_ell_with_m_1": max(ones),
           "verdict": {
               "ladder_identity": "成立（本 M 精確整數列舉，ℓ=0..2970 反例 0）",
               "C1": "成立",
               "C2": "成立",
               "C3": "**不成立**：m≥2 自 ℓ=30 起（ℓ=30/36/40/42/45/46/48/50/51/52/54/55/56/57/58 共 15 個 <60）",
               "C4": "成立"},
           "note": "C3 之正確形式：m_{r+30k} = m_r + k ⟹ m ≥ 2 ⟺ (m_r = 1 且 k ≥ 1) 或 k ≥ 2；"
                   "即於 ℓ ∈ [30,59] 內，凡 m_r = 1 之餘數類即已達 2。",
           "own_checks": {"script": "28_invariant_dim_ladder",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "28_invariant_dim_ladder.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()