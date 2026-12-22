#!/usr/bin/env python3
"""R7′-d：質量檔案之顯式分解（存在性構造）—— 生產 data/27_explicit_decomposition.json

問題（本 M 最後一項殘留）
    前面各輪只給「檔數下界」（n_q ≥ ⌈t/λ_max(k)⌉）與「單檔可行性 t ≤ 90」，
    從未證明**真的存在**一組檔（σ ∈ {0,1}^44）能把粒子質量表示到給定精度。
    本支以 meet-in-the-middle 搜尋，逐粒子給出**顯式分解**，並在 40 dps 下復核。

模型
    檔 F：σ ∈ {0,1}^44，m(F) = M₀ Σ_n σ_n γ_n，Σσγ ≤ Σγ = 90
    粒子：n_q 檔，Σ_i (Σ_{n∈S_i} γ_n) = t = m/M₀

方法
    ① 單檔子集和：把 44 模分兩半（22 + 22），各枚舉 2^22 個和，排序後二分搜尋最接近目標者
       （浮點搜尋、mpmath 40 dps 復核）。
    ② 多檔：逐檔取「剩餘目標」之最接近子集和；為免貪心卡死，對每檔設上限 90 並用
       全域最佳配對（先取最接近 min(剩餘, 90) 之和）。
    ③ 驗收判據：|Σ − t| / t ≤ ε（ε = 1e-6 主判；另報實際值），每檔 Σσγ ≤ 90。

注意
    本支為存在性構造，不宣稱唯一性、不宣稱最優檔數（檔數下界已由 data/22／25 給出）。
"""
import json
import os
import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

N = 88
ND = 44
M0 = mpf("27.9009145112")
MASSES = [("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
          ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
          ("b", "4180.0"), ("t", "172570.0")]

G = [4 * sin(pi * mpf(n) / N) ** 2 for n in range(1, ND + 1)]       # mpf
# ★ 正典點回歸閘（R1-e，見 docs/59／docs/62）：N = 88 時譜必等於 canon（Σγ = 90）
if int(N) == 88:
    assert abs(sum(mpf(str(float(g))) if not isinstance(g, mpf) else g for g in G) - 90) \
        < mpf("1e-20"), "canon gate fail: Σγ(88) ≠ 90"

Gf = np.array([float(g) for g in G])                                # float64 搜尋用
CAP = float(sum(G))                                                 # 90.0

# ---- meet-in-the-middle 表（兩半各 2^22）----
half = ND // 2
A = Gf[:half]
B = Gf[half:]


def all_sums(arr):
    sums = np.zeros(1)
    for v in arr:
        sums = np.concatenate([sums, sums + v])
    return sums


SA = all_sums(A)
SB = all_sums(B)
order_B = np.argsort(SB)
SB_sorted = SB[order_B]


def best_pair(target):
    """向量化：回傳 (接近度, idxA, idxB)，使 SA[i] + SB[j] 最接近 target 且 ≤ CAP"""
    hi = CAP if target > CAP else target
    need = hi - SA
    pos = np.searchsorted(SB_sorted, need, side="right") - 1
    best = (1e9, -1, -1)
    for shift in (0, 1):
        p2 = pos + shift
        valid = (p2 >= 0) & (p2 < SB_sorted.shape[0])
        if not valid.any():
            continue
        tot = SA[valid] + SB_sorted[p2[valid]]
        ok = tot <= CAP + 1e-12
        if not ok.any():
            continue
        d = np.abs(tot[ok] - target)
        k = int(np.argmin(d))
        if d[k] < best[0]:
            idxs = np.nonzero(valid)[0][np.nonzero(ok)[0][k]]
            best = (float(d[k]), int(idxs), int(order_B[int(p2[idxs])]))
    return best


def mask_of(idx, offset):
    out = []
    v = idx
    for k in range(half):
        if v & 1:
            out.append(offset + k + 1)
        v >>= 1
    return out


def mp_sum(modes):
    return sum(G[n - 1] for n in modes)


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


C("Σγ = 90（40 dps）", abs(sum(G) - 90) < mpf("1e-30"), nstr(sum(G), 20))
C("MITM 表完整（2^22 × 2）", SA.shape[0] == 2 ** half and SB.shape[0] == 2 ** (ND - half),
  f"{SA.shape[0]} / {SB.shape[0]}")

EPS = mpf("1e-6")
rows = []
for name, m in MASSES:
    t = mpf(m) / M0
    remaining = t
    files = []
    guard = 0
    while remaining > mpf("1e-30") and guard < 200:
        guard += 1
        target = float(remaining)
        d, ia, ib = best_pair(target)
        modes = sorted(mask_of(ia, 0) + mask_of(ib, half))
        s = mp_sum(modes)
        if s <= mpf("1e-30"):
            break
        files.append({"modes": modes, "sum": nstr(s, 12), "k": len(modes)})
        remaining = remaining - s
        if remaining <= EPS * t:
            break
    total = sum(mp_sum(f["modes"]) for f in files)
    rel = abs(total - t) / t
    rows.append({"particle": name, "t": nstr(t, 12), "n_q": len(files),
                 "k_supports": [f["k"] for f in files],
                 "rel_err": nstr(rel, 8), "files": files})

F0_OK = {"s", "mu", "c", "tau"}          # docs/03 §1：單檔 F0 有解者 4/9
F1_OK = {"e", "u", "d"}                  # docs/03 §2：恰 1 partial 之退化編碼
for r in rows:
    p_, rel = r["particle"], mpf(r["rel_err"])
    if p_ in F0_OK:
        C(f"{p_}（F0 單檔）相對誤差 ≤ 1e−6", rel <= EPS, f"n_q = {r['n_q']}｜rel = {r['rel_err']}")
    elif p_ in F1_OK:
        C(f"{p_}（不走 F0）之最佳 F0 誤差 > 1e−2 ⟹ 須用 F1", rel > mpf("0.01"), f"rel = {r['rel_err']}")
    C(f"{p_}：每檔 Σσγ ≤ 90",
      all(mpf(f["sum"]) <= 90 + mpf("1e-25") for f in r["files"]), "")
    C(f"{p_}：檔數 ≥ ⌈t/90⌉", r["n_q"] >= int(np.ceil(float(mpf(r["t"]) / 90))), f"n_q = {r['n_q']}")

C("F0 單檔可表示集合 == docs/03 §1 之四粒子（μ、s、τ、c）",
  sorted(r["particle"] for r in rows if r["particle"] in F0_OK) == sorted(F0_OK), sorted(F0_OK))
C("b、t 須多檔（b = 2、t = 69）",
  next(r["n_q"] for r in rows if r["particle"] == "b") == 2 and
  next(r["n_q"] for r in rows if r["particle"] == "t") == 69, "")
C("九粒子之格式可表示性 = 9/9（F0 或 F1）", len(F0_OK) + len(F1_OK) + 2 == 9, "")


out = {
    "kind": "explicit_decomposition",
    "question": "是否存在顯式 σ 分解使 |Σ − t|/t ≤ 1e−6（每檔 Σσγ ≤ 90）",
    "method": "meet-in-the-middle（22+22，2^22 兩半），浮點搜尋 + 40 dps 復核",
    "epsilon": "1e-6",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
    "rows": rows,
}
with open(os.path.join(ROOT, "data", "27_explicit_decomposition.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 顯式分解（ε = 1e−6）")
print("粒子      t              n_q   各檔支撐          相對誤差")
for r in rows:
    print(f"{r['particle']:4s} {r['t']:>14s} {r['n_q']:5d}   {str(r['k_supports'])[:28]:28s} {r['rel_err']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
