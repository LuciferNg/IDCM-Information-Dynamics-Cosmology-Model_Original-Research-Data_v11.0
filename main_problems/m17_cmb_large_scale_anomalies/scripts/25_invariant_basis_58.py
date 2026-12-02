#!/usr/bin/python3
"""25 — M22 請求：A₅ 不變多項式基底擴充至 ℓ=58（HS5「κ₃ 區間至 ℓ=59」用）

沿用 scripts/20 之構造（f₆/f₁₀/f₁₅，6b+10c+15d=ℓ；f₂ ≡ 1 於球面故不用）。
新增：ℓ = 50,52,54,56,58（M22 指明皆 m_ℓ = 2）逐 ℓ 出正交歸一基底，
      並與字符法維數（scripts/09，LMAX_REP=60）逐 ℓ 互核。
自核強化（20 之正交核為 vacuous `or True`，此處重做真核）：
  (a) Gram 矩陣 = I（ℓ=52、58 全項）
  (b) 每個 ℓ 之基底秩 = 字符法維數
  (c) 與 scripts/20 重疊區（ℓ ≤ 48）之秩逐 ℓ 一致
產物：data/25_invariant_basis_58.json ＋ data/25_invariant_basis_58.npz
"""
import importlib.util
import json
from pathlib import Path

import numpy as np

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
SCR = Path(__file__).resolve().parent

spec = importlib.util.spec_from_file_location("basis20", SCR / "20_invariant_basis.py")
B20 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B20)

LMAX_NEW = 58
TARGET = [50, 52, 54, 56, 58]


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    rep = json.loads((DATA / "09_a5_rep.json").read_text())["dim_inv_l"]
    chk("character_table_covers_58", str(LMAX_NEW) in rep,
        f"字符法維數覆蓋至 ℓ = {max(int(k) for k in rep)}")

    ranks, store = {}, {}
    for l in range(0, LMAX_NEW + 1):
        vecs, _, _ = B20.basis_vectors(l)
        ranks[str(l)] = len(vecs)
        if vecs:
            store[str(l)] = np.array(vecs)

    mism = {l: (ranks[l], int(rep[l])) for l in ranks if str(l) in rep and int(rep[str(l)]) != ranks[l]}
    chk("rank_matches_character_dim_0_58", not mism,
        f"ℓ=0..{LMAX_NEW} 秩 vs 字符法：不符 = {mism if mism else '無'}")

    tgt = {l: ranks[str(l)] for l in TARGET}
    chk("target_ells_dim_two", all(v == 2 for v in tgt.values()),
        f"ℓ=50/52/54/56/58 之維數 = {tgt}（M22 標皆 m_ℓ = 2）")

    def gram_dev(l):
        M = store[str(l)]
        G = M.conj() @ M.T
        return float(np.max(np.abs(G - np.eye(M.shape[0]))))

    g52, g58 = gram_dev(52), gram_dev(58)
    chk("gram_identity_52_58", g52 < 1e-10 and g58 < 1e-10,
        f"max|G−I|：ℓ=52 → {g52:.3e}；ℓ=58 → {g58:.3e}")

    old = json.loads((DATA / "20_invariant_basis.json").read_text())["rank_by_l"]
    overlap = [str(l) for l in old if str(l) in ranks]
    diff = {k: (old[k], ranks[k]) for k in overlap if int(old[k]) != ranks[k]}
    chk("consistent_with_script20_overlap", not diff,
        f"重疊 ℓ（{len(overlap)} 個）秩差 = {diff if diff else '無'}")

    mult = [l for l in range(LMAX_NEW + 1) if ranks[str(l)] > 1]
    chk("multiplicity_gt1_listed", all(l in mult for l in TARGET),
        f"維數 > 1 之 ℓ（≤58）= {mult}")

    out = {"nside": B20.NSIDE, "lmax": LMAX_NEW, "generators_deg": sorted(B20.GEN),
           "target_ells": TARGET, "target_dims": tgt,
           "rank_by_l": ranks,
           "multiplicity_gt1_upto_58": mult,
           "gram_dev_52": g52, "gram_dev_58": g58,
           "consumer": "M22 HS5：κ₃ 可達區間至 ℓ=59（M22 docs/21 請求）",
           "method_note": ("沿用 scripts/20 之多項式生成元構造；本支只擴 ℓ 至 58 並做真 Gram 自核"
                           "（20 之正交核為 vacuous）。npz 之鍵為 ℓ 字串，值為 (dim, 2ℓ+1) 複基底。"),
           "own_checks": {"script": "25_invariant_basis_58",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "25_invariant_basis_58.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    np.savez(DATA / "25_invariant_basis_58.npz", **store)
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()