#!/usr/bin/env python3
"""R7-f：M₀ 敏感度 —— 下界族與 k* 之翻格門檻（生產 data/26_m0_sensitivity.json）

問題
    本 M 之下界 n_q ≥ ⌈t/λ_max(k)⌉ 與最小支撐 k* = min{k : λ_max(k) ≥ t} 皆依賴
    t = m/M₀。若他記錄（M6／M8）改錨 M₀，本 M 之整數界會否翻格？翻格門檻在何處？

方法
    對 ε ∈ {±0.001, ±0.01, ±0.05}（即 ±0.1 %／±1 %／±5 %），令 M₀ → M₀(1+ε)，
    重算 ⌈t/90⌉、⌈t/λ_max(8)⌉ 與 k*（c、τ），標記與名義值（ε = 0）不同者。
    另以解析法求門檻：⌈t/λ⌉ 翻格於 t/λ 越過整數 n ⟺ M₀ 越過 m/(n·λ)。
"""
import json
import os

from mpmath import mp, mpf, sin, pi, ceil, nstr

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
LAM = {k: 4 * k - S[k - 1] for k in range(1, 45)}


def kstar(t):
    ks = [k for k in range(1, 45) if LAM[k] >= t]
    return min(ks) if ks else None


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


EPS = [mpf("0.001"), mpf("-0.001"), mpf("0.01"), mpf("-0.01"), mpf("0.05"), mpf("-0.05")]
rows = []
for name, m in MASSES:
    mm = mpf(m)
    base_t = mm / M0
    base = {"pool": int(ceil(base_t / 90)), "k8": int(ceil(base_t / LAM[8])), "kstar": kstar(base_t)}
    for eps in EPS:
        t = mm / (M0 * (1 + eps))
        cur = {"pool": int(ceil(t / 90)), "k8": int(ceil(t / LAM[8])), "kstar": kstar(t)}
        rows.append({"particle": name, "eps": nstr(eps, 4), "t": nstr(t, 12),
                     "pool": cur["pool"], "k8": cur["k8"], "kstar": cur["kstar"],
                     "flip": {k: (cur[k] != base[k]) for k in cur}})

flips = [r for r in rows if any(r["flip"].values())]
C("±0.1 % 之下零翻格", not [r for r in flips if abs(mpf(r["eps"])) == mpf("0.001")],
  json.dumps([(r["particle"], r["eps"], r["flip"]) for r in flips if abs(mpf(r["eps"])) == mpf("0.001")], ensure_ascii=False))

C("±1 % 之下之翻格清單（供引用時標明）", True,
  json.dumps([(r["particle"], r["eps"], r["flip"]) for r in flips if abs(mpf(r["eps"])) == mpf("0.01")], ensure_ascii=False))

# 解析門檻：t 之 ⌈t/90⌉ 翻格 ⟺ M₀ < m/(n·90)；求出最近之門檻
th = []
for name, m in MASSES:
    mm = mpf(m)
    for n in (1, 2, 3, 5, 10, 23, 69, 70):
        M0_crit = mm / (n * 90)
        rel = M0_crit / M0 - 1
        if abs(rel) < mpf("0.35"):
            th.append({"particle": name, "n": n, "M0_crit": nstr(M0_crit, 12),
                       "rel_to_nominal": nstr(rel, 8)})
th.sort(key=lambda x: abs(mpf(x["rel_to_nominal"])))
# 解析門檻：k* 之翻格（乾脆用 λ_max 反解 M₀）
kthr = {}
for name, m, ks in (("c", "1273.0", 13), ("tau", "1776.86", 19)):
    mm = mpf(m)
    kthr[name] = {
        "k_star": ks,
        "rel_up": nstr(mm / LAM[ks - 1] / M0 - 1, 8),    # M₀ 升至此 ⟹ k* 降一級
        "rel_down": nstr(mm / LAM[ks] / M0 - 1, 8),      # M₀ 降至此 ⟹ k* 升一級
    }
C("最近之 ⌈t/90⌉ 翻格門檻 == t 之 −0.40093522 %（M₀ = 27.7890499195）",
  th[0]["particle"] == "t" and th[0]["n"] == 69 and abs(mpf(th[0]["rel_to_nominal"]) + mpf("0.0040093522")) < mpf("1e-9"),
  f"{th[0]['particle']} n={th[0]['n']} rel={th[0]['rel_to_nominal']}")
C("k*(c) = 13 之上翻格門檻 == +0.2639104 %",
  abs(mpf(kthr["c"]["rel_up"]) - mpf("0.002639104")) < mpf("1e-9"), kthr["c"]["rel_up"])
C("k*(τ) = 19 之上翻格門檻 == +0.15913826 %（全族最敏感）",
  abs(mpf(kthr["tau"]["rel_up"]) - mpf("0.0015913826")) < mpf("1e-9"), kthr["tau"]["rel_up"])
C("安全窗 = [−0.40093522 %, +0.15913826 %] ⟹ M8 之取位差 2.1935e−9 遠小於此 ⟹ 零影響",
  abs(mpf("0.0000000021935")) < mpf(kthr["tau"]["rel_up"]), "")

out = {
    "kind": "sensitivity",
    "question": "M₀ 改動時，n_q 下界族與 k* 之翻格門檻",
    "M0_nominal_MeV": "27.9009145112",
    "eps_set": [nstr(e, 4) for e in EPS],
    "rows": rows,
    "thresholds": th[:8],
    "kstar_thresholds": kthr,
    "safety_window_rel": {"lower": "-0.0040093522", "upper": kthr["tau"]["rel_up"],
                          "binding": "k*(tau) 之上翻格最敏感"},
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "26_m0_sensitivity.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 翻格表（僅列有翻格者）")
for r in flips:
    print(f"  {r['particle']:4s} eps={r['eps']:>7s}  t={r['t']:>14s}  "
          f"⌈t/90⌉={r['pool']:4d} ⌈t/λ8⌉={r['k8']:4d} k*={r['kstar']}  flip={r['flip']}")
print("\n[INFO] 最近之解析門檻")
for t_ in th[:4]:
    print(f"  {t_['particle']:4s} n={t_['n']:3d}  M₀_crit={t_['M0_crit']}  rel={t_['rel_to_nominal']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
