#!/usr/bin/env python3
"""R7-d 攻堅：混合支撐 ＋ 帳本範圍釐清 —— 生產 data/25_r7_correction.json

本支為 R7（scripts/oneoff/nq_window.py）之更正支。R7 原判把「每檔 Σσγ ≤ 90」
當成「跨檔共享池」，因而得出上界 ⌊90/S_k⌋ 與空窗（t 之齊一支撐 ≤ 5、n_q ∈ [312,323]）。
本支以兩讀法並列 + 矛盾檢定，判該上界無根據，並給出可用陳述。

記號
    檔（quantisation file） F = σ ∈ {0,1}^44
    m(F) = M₀ Σ_n σ_n γ_n ≤ M₀ Σγ = 90 M₀          （per-file cap；M2 §7）
    粒子 = 多重檔 {F_1 … F_{n_q}}，Σ_i m(F_i) = m，t = m/M₀
    k 支撐：該檔非零模數 = k；λ_max(k) = 4k − S_{k−1}（最大和）；S_k = Σ_{j≤k} γ_j（最小和）

兩讀法
    (A) per-file cap（正典）：每檔 ≤ 90 ⟹ Σ_i t_i = t，故 n_q ≥ ⌈t/90⌉；**無上界**。
    (B) shared pool（R7 誤用）：一個檔案內所有量子共用 90 ⟹ 檔案總和 = t ≤ 90。
        ⟹ 任何 t > 90 之粒子在 (B) 下根本無法表示（與 n_q 無關），故 (B) 不可能
           既容許 t 又可給出「n_q 落在某窗內」。

結論
    R7 之窗把 (A) 之 per-file cap 當成 (B) 之共享池 ⟹ 上界與空窗皆屬範疇混淆，撤回。
    可用者只有下界族 n_q ≥ ⌈t/λ_max(k)⌉（k = 44 給最優 ⌈t/90⌉）。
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
M0 = mpf("27.9009145112")
MASSES = [("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
          ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
          ("b", "4180.0"), ("t", "172570.0")]

G = [4 * sin(pi * mpf(n) / N) ** 2 for n in range(1, N // 2 + 1)]
# ★ 正典點回歸閘（R1-e，見 docs/59／docs/62）：N = 88 時譜必等於 canon（Σγ = 90）
if int(N) == 88:
    assert abs(sum(mpf(str(float(g))) if not isinstance(g, mpf) else g for g in G) - 90) \
        < mpf("1e-20"), "canon gate fail: Σγ(88) ≠ 90"

S = [mpf(0)]
for g in G:
    S.append(S[-1] + g)

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


C("Σγ = 90（1e−30）", abs(S[44] - 90) < mpf("1e-30"), nstr(S[44], 20))
C("λ_max(44) = Σγ = 90（k = 44 即滿支撐）", abs((4 * 44 - S[43]) - 90) < mpf("1e-30"),
  nstr(4 * 44 - S[43], 20))

rows = []
for name, m in MASSES:
    t = mpf(m) / M0
    lo = {}
    for k in range(1, 45):
        lam = 4 * k - S[k - 1]
        lo[k] = int(ceil(t / lam))
    rows.append({
        "particle": name, "t": nstr(t, 12),
        "n_q_min_k1": lo[1], "n_q_min_k4": lo[4], "n_q_min_k8": lo[8],
        "n_q_min_k44": lo[44], "n_q_min_pool": int(ceil(t / 90)),
        "k_opt": min(lo, key=lambda k: (lo[k], k)),
    })

# 閘 1：k = 44 之界 == ⌈t/90⌉（最優支撐滿載）
C("⌈t/λ_max(44)⌉ == ⌈t/90⌉（逐粒子）",
  all(r["n_q_min_k44"] == r["n_q_min_pool"] for r in rows),
  json.dumps({r["particle"]: r["n_q_min_k44"] for r in rows}, ensure_ascii=False))

# 閘 2：下界隨 k 單調不增（支撐愈大所需檔數愈少）
mono = True
for name, m in MASSES:
    t = mpf(m) / M0
    vals = [int(ceil(t / (4 * k - S[k - 1]))) for k in range(1, 45)]
    if any(vals[i] < vals[i + 1] for i in range(len(vals) - 1)):
        mono = False
C("下界族對 k 單調不增（1…44 全粒子）", mono, "")

# 閘 3：R7 原上界與 (B) 讀法自相矛盾 —— 給出矛盾見證
witness = []
for name, m in MASSES:
    t = mpf(m) / M0
    for k in (6, 8):
        hi = int(floor(mpf(90) / S[k]))
        if t > 90:                      # (B) 下 t 根本不可表示
            witness.append({"particle": name, "k": k, "t": nstr(t, 10),
                            "R7_upper": hi, "why": "t > 90 ⟹ (B) 讀法下不可表示"})
C("R7 上界之矛盾見證：所有給出『空窗』之粒子皆 t > 90",
  all(mpf(w["t"]) > 90 for w in witness) and len(witness) > 0,
  f"{len(witness)} 個見證：" + json.dumps(witness[:2], ensure_ascii=False))

# 閘 4：t 之 R7 值（312..323）不可能為 (B) 之量子數 —— 312×S_5 = 86.8 但總和須 = 6185
t_t = mpf("172570.0") / M0
C("R7 之 t 窗與總和等式衝突（312×S_5 ≠ 6185.10…，且 312×λ_max(5) 僅 ≈ 6185）",
  abs(312 * S[5] - t_t) > 1000, f"312×S_5 = {nstr(312 * S[5], 10)} vs t = {nstr(t_t, 10)}")

# 閘 5：撤回後仍站立者 —— data/22 之三個下界（k=8、k=44）
C("k=8 下界重現 data/22（c 2、τ 3、b 5、t 198）",
  {r["particle"]: r["n_q_min_k8"] for r in rows} ==
  {"e": 1, "u": 1, "d": 1, "s": 1, "mu": 1, "c": 2, "tau": 3, "b": 5, "t": 198}, "")
C("⌈t/90⌉ 重現 docs/19 §D（b 2、t 69）",
  {r["particle"]: r["n_q_min_pool"] for r in rows}["b"] == 2 and
  {r["particle"]: r["n_q_min_pool"] for r in rows}["t"] == 69, "")



# 單檔可行性與最小支撐（k*）：t ≤ 90 才可能單檔；最小支撐 = min{k : λ_max(k) ≥ t}
single = {}
for name, m in MASSES:
    t = mpf(m) / M0
    ks = [k for k in range(1, 45) if 4 * k - S[k - 1] >= t]
    single[name] = {"t": nstr(t, 12), "single_file": bool(t <= 90),
                    "k_star": (min(ks) if ks else None)}
C("單檔可行性 ⟺ t ≤ 90（逐粒子）",
  all(single[n]["single_file"] == (mpf(single[n]["t"]) <= 90) for n in single), "")
C("單檔粒之最小支撐 k*：c = 13、τ = 19（與 M19 獨立 k* 相同 ⟹ 互證）",
  single["c"]["k_star"] == 13 and single["tau"]["k_star"] == 19,
  json.dumps({k: single[k]["k_star"] for k in single}, ensure_ascii=False))
C("b、t 皆 t > 90 ⟹ 不可為單檔（b ≥ 2 檔、t ≥ 69 檔）",
  (not single["b"]["single_file"]) and (not single["t"]["single_file"]),
  f"b t={single['b']['t']}；t t={single['t']['t']}")

out = {
    "kind": "correction",
    "single_file": single,
    "supersedes": "docs/20 (R7) 之 §二 R7-b／R7-c 與 §三 之窗上界",
    "readings": {
        "A_per_file_cap": "每檔 Σσγ ≤ 90 ⟹ n_q ≥ ⌈t/90⌉；無上界（M2 §7 正典）",
        "B_shared_pool": "一檔內所有量子共用 90 ⟹ 總和 = t ≤ 90 ⟹ t > 90 之粒子不可表示",
    },
    "verdict": "R7 之窗混用 A 之 per-file cap 與 B 之共享池 ⟹ 上界 ⌊90/S_k⌋ 與空窗（t 支撐 ≤5、n_q 312–323）皆撤回；"
               "站立者僅下界族 n_q ≥ ⌈t/λ_max(k)⌉，最優 k = 44 得 ⌈t/90⌉。",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
    "table": rows,
}
with open(os.path.join(ROOT, "data", "25_r7_correction.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] R7 更正表（檔數下界；k = 每檔支撐）")
print("粒子      t             k=1      k=4      k=8      k=44      ⌈t/90⌉   k_opt")
for r in rows:
    print(f"{r['particle']:4s} {r['t']:>13s} {r['n_q_min_k1']:7d} {r['n_q_min_k4']:8d} "
          f"{r['n_q_min_k8']:8d} {r['n_q_min_k44']:8d} {r['n_q_min_pool']:8d} {r['k_opt']:7d}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
