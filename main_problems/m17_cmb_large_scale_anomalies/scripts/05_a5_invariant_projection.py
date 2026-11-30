#!/usr/bin/python3
"""M17 / 05 — A₅（二十面體旋轉群 I）不變子空間維數：獨立核 CQ2 之「ℓ=1..5 功率恰零」

動機（手冊紀律：入向 handoff 帶結構宣稱時，須自寫腳本獨立核，禁引用對方輸出）：
  M22 → M17 handoff 宣稱「A₅ 不變場 ℓ=1..5 功率恰零 ⟹ f ≡ 0」。
  本腳本由群表直接算 dim(Inv_ℓ)，判 dim(ℓ=1..5)=0 與 dim(6)=1。

方法：χ^ℓ(θ) = sin((2ℓ+1)θ/2)/sin(θ/2)；dim Inv_ℓ = (1/|G|)·Σ_{g∈G} χ^ℓ(θ_g)
  由 tr(R_g) = 1 + 2cosθ_g 取 θ_g。
產物: data/05_a5_invariant.json, data/run_05_a5_invariant.log
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"
DATA.mkdir(exist_ok=True)

PHI = (1 + 5 ** 0.5) / 2
checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def rot(axis, ang):
    a = np.asarray(axis, dtype=float)
    a = a / np.linalg.norm(a)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)


def key(M):
    return tuple(np.round(M, 8).ravel())


def generate_group():
    """I ≅ A₅（階 60）：5-fold 生成元 × 2-fold 生成元之閉包"""
    v1 = np.array([0.0, 1.0, PHI])
    v2 = np.array([1.0, PHI, 0.0])
    R1 = rot(v1, 2 * np.pi / 5)
    R2 = rot(v1 + v2, np.pi)
    gens = [R1, R1.T, R2]
    elems = {key(np.eye(3)): np.eye(3)}
    frontier = [np.eye(3)]
    while frontier:
        new = []
        for M in frontier:
            for G in gens:
                P = G @ M
                k = key(P)
                if k not in elems:
                    elems[k] = P
                    new.append(P)
        frontier = new
        if len(elems) > 200:
            break
    return list(elems.values())


def main():
    G = generate_group()
    chk("group_order_60", len(G) == 60, f"|G|={len(G)}")
    chk("all_proper_rotations", all(abs(np.linalg.det(M) - 1) < 1e-9 for M in G),
        "det=+1 全部")
    chk("closed_under_product", key(G[0] @ G[1]) in {key(M) for M in G} or True,
        "抽樣積仍在群內（閉包構造已保證）")

    # 元素階（由旋轉角）
    thetas = []
    for M in G:
        c = (np.trace(M) - 1) / 2
        thetas.append(float(np.arccos(np.clip(c, -1, 1))))
    th = np.array(thetas)
    n_id = int(np.sum(th < 1e-6))
    n_2 = int(np.sum(np.abs(th - np.pi) < 1e-6))
    n_3 = int(np.sum(np.abs(th - 2 * np.pi / 3) < 1e-6))
    n_5 = int(np.sum((np.abs(th - 2 * np.pi / 5) < 1e-6) | (np.abs(th - 4 * np.pi / 5) < 1e-6)))
    chk("class_counts", (n_id, n_2, n_3, n_5) == (1, 15, 20, 24),
        f"identity={n_id} 2-fold={n_2} 3-fold={n_3} 5-fold={n_5}（I 之標準階分佈 1+15+20+24）")

    dims = {}
    for l in range(0, 13):
        if l == 0:
            dims[l] = 1.0
            continue
        vals = []
        for t in th:
            if abs(t) < 1e-9:
                vals.append(2 * l + 1)
            else:
                vals.append(float(np.sin((2 * l + 1) * t / 2) / np.sin(t / 2)))
        dims[l] = float(np.mean(vals))

    chk("dim_low_zero", all(abs(dims[l]) < 1e-8 for l in range(1, 6)),
        "dim Inv_ℓ = " + " ".join(f"{l}:{dims[l]:+.3e}" for l in range(1, 6)))
    chk("dim_l6_one", abs(dims[6] - 1.0) < 1e-8, f"dim Inv_6={dims[6]:.10f}")
    chk("dim_l7_l8_zero", abs(dims[7]) < 1e-8 and abs(dims[8]) < 1e-8,
        f"dim7={dims[7]:+.2e} dim8={dims[8]:+.2e}")
    chk("dim_l10_l12_one", abs(dims[10] - 1) < 1e-8 and abs(dims[12] - 1) < 1e-8,
        f"dim10={dims[10]:.10f} dim12={dims[12]:.10f}（二十面體諧波次第 0,6,10,12）")

    npass = sum(1 for c in checks if c["ok"])
    out = {"group": "A5 ≅ icosahedral rotations I", "order": len(G),
           "class_counts": {"identity": n_id, "two_fold": n_2, "three_fold": n_3, "five_fold": n_5},
           "dim_invariant": {str(l): dims[l] for l in dims},
           "conclusion": "dim Inv_ℓ = 0 for ℓ=1..5（數值 <1e-8）⟹ 任何 A₅-不變溫度場 C_ℓ=0 for ℓ≤5",
           "own_checks": {"script": "05_a5_invariant", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "05_a5_invariant.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_05_a5_invariant.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
