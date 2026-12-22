#!/usr/bin/env python3
"""n_q 可行窗（capacity window）—— 生產 data/24_nq_window.json

定義（零新常數；γ 為 ζ₈₈ 正典譜）
    γ_n = 4 sin²(πn/88)，n = 1…44，Σγ = 90
    λ_max(k) = 4k − Σ_{j<k} γ_j        （k 個模可達之最大和：取 k 個最大者）
    S_k      = Σ_{j≤k} γ_j             （k 個模之最小和：取 k 個最小者）
    n_q 窗   = [ ⌈ t / λ_max(k) ⌉ , ⌊ 90 / S_k ⌋ ]，t = m / M₀

語義
    下界 = 容量必要條件（n_q 個量子各以 k 個模最多給 λ_max(k)）
    上界 = 預算必要條件（n_q 個量子各以 k 個模最少耗 S_k，池級總量 ≤ Σγ = 90）
    lo > hi ⟹ 該 (粒子, k) 組合在結構上不可行 ⟹ 判「此支撐類被排除」

注意
    本支置於 scripts/oneoff/：不入 L1 十六支掃描集（glob 為 scripts/[0-9][0-9]_*.py），
    故不影響既有 16/16 認證；輸出已登 audit_chain.py 之 RAW_INPUTS 以外之生產鏈
    （由本支直接產生，免手工）。
"""
import json
import os

from mpmath import mp, mpf, sin, pi, ceil, floor, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

N = 88
ND = N // 2                      # 44 模
M0 = mpf("27.9009145112")        # v11 正典錨（自由度一）
MASSES = [                       # (名, MeV) —— 與 data/inputs.json 同值
    ("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
    ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
    ("b", "4180.0"), ("t", "172570.0"),
]

G = [4 * sin(pi * mpf(n) / N) ** 2 for n in range(1, ND + 1)]
# ★ 正典點回歸閘（R1-e，見 docs/59／docs/62）：N = 88 時譜必等於 canon（Σγ = 90）
if int(N) == 88:
    assert abs(sum(mpf(str(float(g))) if not isinstance(g, mpf) else g for g in G) - 90) \
        < mpf("1e-20"), "canon gate fail: Σγ(88) ≠ 90"

S = [mpf(0)]
for g in G:
    S.append(S[-1] + g)

chk = []


def chk_append(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


chk_append("Σγ = 90（精確至 1e−30）", abs(sum(G) - 90) < mpf("1e-30"),
           f"Σγ = {nstr(sum(G), 20)}")
chk_append("γ_1 = 4sin²(π/88)", abs(G[0] - 4 * sin(pi / N) ** 2) < mpf("1e-35"),
           f"γ_1 = {nstr(G[0], 12)}")
chk_append("γ_44 = 4", abs(G[-1] - 4) < mpf("1e-30"), f"γ_44 = {nstr(G[-1], 9)}")
chk_append("λ_max(8) = 31.296348212（對 data/22）",
           abs((4 * 8 - S[7]) - mpf("31.296348212")) < mpf("1e-10"),
           f"λ_max(8) = {nstr(4 * 8 - S[7], 12)}")
chk_append("λ_max(4) = 15.9288408449（對 data/22）",
           abs((4 * 4 - S[3]) - mpf("15.9288408449")) < mpf("1e-9"),
           f"λ_max(4) = {nstr(4 * 4 - S[3], 12)}")
chk_append("λ_max(k) 單調遞增 k = 1…9",
           all(4 * k - S[k - 1] < 4 * (k + 1) - S[k] for k in range(1, 9)), "")
chk_append("S_k 單調遞增 k = 1…9",
           all(S[k] < S[k + 1] for k in range(1, 9)), "")

rows = []
for name, m in MASSES:
    t = mpf(m) / M0
    for k in range(1, 10):
        lam = 4 * k - S[k - 1]
        lo = int(ceil(t / lam))
        hi = int(floor(mpf(90) / S[k]))
        rows.append({
            "particle": name, "k": k, "t": nstr(t, 12),
            "lambda_max": nstr(lam, 12), "S_k": nstr(S[k], 12),
            "n_q_min": lo, "n_q_max": hi, "empty": lo > hi,
        })

# 交叉核：k = 8 之下界須等於 data/22 之支撐 ≤8 界
ref22 = {"e": 1, "u": 1, "d": 1, "s": 1, "mu": 1, "c": 2, "tau": 3, "b": 5, "t": 198}
got = {r["particle"]: r["n_q_min"] for r in rows if r["k"] == 8}
chk_append("k = 8 下界 == data/22 支撐界（逐粒子）", got == ref22, json.dumps(got, ensure_ascii=False))
ref22b = {"e": 1, "u": 1, "d": 1, "s": 1, "mu": 1, "c": 3, "tau": 4, "b": 10, "t": 389}
got4 = {r["particle"]: r["n_q_min"] for r in rows if r["k"] == 4}
chk_append("k = 4 下界 == data/22 四模界（逐粒子）", got4 == ref22b, json.dumps(got4, ensure_ascii=False))

empty = [(r["particle"], r["k"]) for r in rows if r["empty"]]
chk_append("空窗集合 == t × {6,7,8,9}（唯一被排除者為頂夸克之高支撐類）",
           empty == [("t", 6), ("t", 7), ("t", 8), ("t", 9)], f"empty = {empty}")
tk = {r["k"]: (r["n_q_min"], r["n_q_max"]) for r in rows if r["particle"] == "t"}
chk_append("t 之可行支撐上限 = 5（k = 6 起空窗）",
           max(k for k, (lo, hi) in tk.items() if lo <= hi) == 5, json.dumps({str(k): v for k, v in tk.items()}))
chk_append("t 於 k = 5 之窗 = [312, 323]（十二個整數，含端點）",
           tk[5] == (312, 323) and (tk[5][1] - tk[5][0] + 1) == 12, f"{tk[5]}")
chk_append("其上界 ⌊90/S_k⌋ 隨 k 嚴格遞減（k = 1…9）",
           all(int(floor(mpf(90) / S[k])) > int(floor(mpf(90) / S[k + 1])) for k in range(1, 9)), "")

# 類別可用性判據（等價形式）：λ_max(k)/S_k ≥ t/Σγ  ⟺  窗非空
RATIO = {k: (4 * k - S[k - 1]) / S[k] for k in range(1, 10)}
t_t = mpf("172570.0") / M0
chk_append("可用性判據 ⟺ 窗非空（9 粒子 × k 1–9 全項等價）",
           all(((r["n_q_min"] <= r["n_q_max"]) == (RATIO[r["k"]] >= mpf(r["t"]) / 90)) for r in rows), "")
chk_append("t 之判據臨界落在 k = 5 與 k = 6 之間（比值 71.31 > 68.72 > 51.68）",
           RATIO[5] > t_t / 90 > RATIO[6],
           f"λ/S: k5 = {nstr(RATIO[5], 8)}｜k6 = {nstr(RATIO[6], 8)}｜t/Σγ = {nstr(t_t / 90, 8)}")

out = {
    "kind": "derived_capacity_window",
    "definitions": {
        "gamma_n": "4 sin^2(pi n / 88), n = 1..44, sum = 90",
        "lambda_max(k)": "4k - sum_{j<k} gamma_j  (max sum with k modes)",
        "S_k": "sum_{j<=k} gamma_j  (min sum with k modes)",
        "window": "n_q in [ ceil(t/lambda_max(k)), floor(90/S_k) ], t = m/M0",
        "M0_MeV": "27.9009145112",
    },
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
    "ratio_lambda_over_S": {str(k): nstr(RATIO[k], 12) for k in range(1, 10)},
    "ratio_criterion": "window non-empty <=> lambda_max(k)/S_k >= t/sum(gamma)",
    "table": rows,
}
with open(os.path.join(ROOT, "data", "24_nq_window.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] n_q 可行窗（k = 支撐上限；窗 = n_q_min..n_q_max）")
print("粒子      t             k=1          k=2          k=4          k=8")
for name, _ in MASSES:
    cells = []
    for k in (1, 2, 4, 8):
        r = next(x for x in rows if x["particle"] == name and x["k"] == k)
        cells.append(f"{r['n_q_min']}..{r['n_q_max']}{'✗' if r['empty'] else ''}")
    t = next(x for x in rows if x["particle"] == name)["t"]
    print(f"{name:4s} {t:>13s}  " + " ".join(f"{c:>12s}" for c in cells))
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
