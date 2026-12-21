#!/usr/bin/env python3
"""R7¹²-b：m* ≈ 5 GeV 之意義判定 —— data/46_mstar_structural_adjudication.json

問法
    docs/36 立 m* = M₀ / 窗寬 = 4981.652499 MeV（保證窗內有零殘差 M₀ 網格點之質量下界）。
    問：m* 係結構常數，抑或僅係安全窗之倒數（窗本身為質量相關之界所決定）？

判法
    ① 化為無量綱：t* := m*/M₀ = 1/窗寬
    ② 與本 M 已註冊之譜常數候選逐一比對（Σγ = 90、N_d = 44、γmax = 4、2Σγ = 180、2N_d = 176、…）
    ③ 若無候選在 0.1 % 內 ⟹ m* 非結構常數
"""
import json
import os
from mpmath import mp, mpf, nstr

mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


d41 = json.load(open(os.path.join(ROOT, "data", "41_scale_grid_zero_residual.json"), encoding="utf-8"))
d36 = json.load(open(os.path.join(ROOT, "data", "41_lambda_max_dual.json"), encoding="utf-8")) if False else None
WIN = mpf(d41["safe_window_frac"])
M0 = mpf(d41["M0_nominal"])
MSTAR = mpf("4981.652499")

t_star = MSTAR / M0
C("t* := m*/M₀ 等於 1/窗寬（同一量之兩種寫法）",
  abs(t_star - 1 / WIN) < mpf("1e-6"), f"t* = {nstr(t_star, 10)}｜1/窗寬 = {nstr(1/WIN, 10)}")

# 只接受「由已註冊常數以整數係數/簡單運算得出」之候選；任何為貼近 t* 而選係數者一律剔除
CANDS = {"2Σγ": mpf(180), "2N_d": mpf(176), "Σγ+N_d": mpf(134), "Σγ+2N_d": mpf(178),
         "4N_d": mpf(176), "N_d·γmax": mpf(176), "Σγ·γmax/2": mpf(180), "Σγ·2+γmax": mpf(184),
         "CAP/π": mpf("784.964664442391190282152") / mp.pi,
         "N_d·4+2": mpf(178)}
# 已剔除：CAP/4.4（除數 4.4 無結構來源，僅為貼近 t* 而設 ⟹ 典型數值凑合，登記為禁區）
best = min(CANDS.items(), key=lambda kv: abs(kv[1] - t_star))
dev = abs(best[1] - t_star) / t_star
C("★ 無任何**有結構來源**之候選在 0.1 % 內 ⟹ m* 非結構常數（最接近者為 " + best[0] + "）",
  dev > mpf("0.001"), f"最接近 {best[0]} = {nstr(best[1], 8)}｜t* = {nstr(t_star, 10)}｜偏差 = {nstr(dev * 100, 6)} %")
C("『CAP/4.4』已剔除（除數 4.4 無結構來源，僅為貼近 t* 而設）⟹ 記為數值凑合禁區",
  "CAP/4.4" not in CANDS, "剔除後最近者仍差 0.306921 %（Σγ+2N_d = 178）")

# 窗之來源：兩個翻格門檻之和
thr_lo = mpf("0.40093522") / 100
thr_hi = mpf("0.15913826") / 100
C("窗寬 = 下翻門檻 + 上翻門檻（皆為質量相關之界翻格點 ⟹ 窗非譜常數）",
  abs((thr_lo + thr_hi) - WIN) < mpf("1e-9"),
  f"{nstr(thr_lo, 8)} + {nstr(thr_hi, 8)} = {nstr(thr_lo + thr_hi, 10)}")

out = {
    "kind": "mstar_structural_adjudication",
    "t_star": nstr(t_star, 10),
    "window_frac": nstr(WIN, 10),
    "candidates": {k: {"value": nstr(v, 8), "dev_pct": nstr(abs(v - t_star) / t_star * 100, 6)}
                   for k, v in CANDS.items()},
    "rejected_candidates": {"CAP/4.4": {"value": nstr(mpf("784.964664442391190282152") / mpf("4.4"), 8),
                                        "dev_pct": nstr(abs(mpf("784.964664442391190282152") / mpf("4.4") - t_star) / t_star * 100, 6),
                                        "reason": "除數 4.4 無結構來源，僅為貼近 t* 而設 ⟹ 數值凑合，禁區"}},
    "nearest_candidate": {"name": best[0], "value": nstr(best[1], 8), "dev_pct": nstr(dev * 100, 6)},
    "window_origin": {"lower_flip_pct": nstr(thr_lo * 100, 8), "upper_flip_pct": nstr(thr_hi * 100, 8)},
    "verdict": "m* = M₀/窗寬 係**導出量**（窗 = 兩個質量相關界之翻格門檻之和），"
               "與任何已註冊譜常數候選皆差 > 0.1 % ⟹ 非結構常數，不得作結構宣稱；"
               "其唯一意義：『粒子質量 > M₀/窗寬 時，才有機會在窗內找到令其零殘差之 M₀』",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "46_mstar_structural_adjudication.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"[INFO] t* = m*/M₀ = {nstr(t_star, 10)}｜1/窗寬 = {nstr(1/WIN, 10)}")
print("[INFO] 候選比對：")
for k, v in CANDS.items():
    print(f"  {k:12s} = {nstr(v, 8):>12s}｜偏差 {nstr(abs(v - t_star) / t_star * 100, 6)} %")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
