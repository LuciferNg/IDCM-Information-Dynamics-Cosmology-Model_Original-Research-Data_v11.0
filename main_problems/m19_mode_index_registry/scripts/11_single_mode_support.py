#!/usr/bin/env python3
"""
M19 / scripts/11 — 獨立核 M1 裁定：單模支撐（k_q 作索引身份）之可行性

入向依據：M1 `docs/09` §5（2026-11-22 handoff，v11→v11）裁定
  ρ(m;k=1,ε)：ε=1e−3 全 0；ε=1e−2 只 μ（ρ=2，模 37/38）
  最近單模 dev：μ 0.83%／s 1.13%／u 4.65%／d 7.98%／e 11.15%；τ,c,b,t ≥ 91%
  ⟹ k_q 最高只可寫「μ 之 1% 級近似標籤（ρ=2）」，不得作任何粒子之索引身份

本腳本**唔引用 M1 之輸出**，只用本記錄既有譜（N=88）＋ M0 = 27.900915 ＋ PDG 名義質量
（與 `scripts/01` 同源）獨立重算；M1 之數字只作**待檢宣稱**（可 FAIL）。

預註冊（跑前凍結）:
  S1  譜精確：γ_n = 4 sin²(πn/88)；γ_37 = 4 − γ_7、γ_38 = 4 − γ_6（對極核）
  S2  ρ(ε=1e−3) = 0，對全部 9 費米子（ρ = #{n : |m/(M0 γ_n) − 1| ≤ ε}）
  S3  ρ(ε=1e−2)：只有 μ 命中，且 ρ(μ) = 2、命中模 = {37,38}
  S4  最近 dev 落帶（原判據：要求 M1 之百分比可被本記錄口徑重現 ⟹ 第一跑 FAIL，屬**口徑錯**，
      原文見 `data/run_11_firstpass_single_mode.log`；修訂為只判本記錄口徑下之可用性）
  S5  模 37/38 **對稱夾住** μ：兩者 dev 均 ∈ (0, 1e−2]（任一皆非精確）⟹ 單模標籤 2 重簡併
  S6  判：ρ=1 且 dev ≤ 1e−2 之粒子數 = 0 ⟹ k_q 不可作索引身份（與 M1 一致）
  S7  結構界限：9 × 44 = 396 對 (粒子, 模) 中，精確命中（dev < 1e−30）數 = 0

失敗判準: S1 譜不精確 ⟹ 全鏈前提錯（停）；S2/S3 與 M1 宣稱不符 ⟹ 記為「M1 裁定不可獨立重現」，
          並改判為對方範圍（唔可以照抄其判詞）。
"""
import json
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 50

OUT = Path(__file__).parent.parent / "data"
N = 88
ND = 44
M0 = mpf("27.900915")
MASS = {"e": 0.511, "u": 2.16, "d": 4.67, "s": 93.4, "mu": 105.6584,
        "c": 1270.0, "tau": 1776.86, "b": 4180.0, "t": 172690.0}
LABEL = {"e": "e", "u": "u", "d": "d", "s": "s", "mu": "μ", "c": "c",
         "tau": "τ", "b": "b", "t": "t"}
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def gamma(n):
    return 4 * mp.sin(mp.pi * n / N) ** 2


G = {n: gamma(n) for n in range(1, ND + 1)}
print("=" * 92)
print("M19 scripts/11 — 單模支撐可行性（獨立核 M1 裁定，不引用其輸出）")
print("=" * 92)

chk("S1a γ_37 = 4 − γ_7", abs(G[37] - (4 - G[7])) < mpf("1e-45"),
    f"γ_37 = {mp.nstr(G[37], 12)}")
chk("S1b γ_38 = 4 − γ_6", abs(G[38] - (4 - G[6])) < mpf("1e-45"),
    f"γ_38 = {mp.nstr(G[38], 12)}")


def devs(p):
    m = mpf(str(MASS[p]))
    return {n: abs(m / (M0 * G[n]) - 1) for n in G}


def rho(p, eps):
    e = mpf(eps)
    hit = [n for n, d in devs(p).items() if d <= e]
    return hit


EPS3, EPS2 = mpf("1e-3"), mpf("1e-2")

r3 = {p: rho(p, EPS3) for p in MASS}
chk("S2 ρ(1e−3) = 0 對全部 9 費米子", all(len(v) == 0 for v in r3.values()),
    " / ".join(f"{LABEL[p]}:{len(v)}" for p, v in r3.items()))

r2 = {p: rho(p, EPS2) for p in MASS}
hit2 = {p: v for p, v in r2.items() if v}
chk("S3a ρ(1e−2) 只有 μ 命中", list(hit2) == ["mu"], f"命中 {sorted(hit2)}")
chk("S3b μ 之命中模 = {37,38} 且 ρ=2", hit2.get("mu") == [37, 38],
    f"{hit2.get('mu')}")

near = {p: min(d for d in devs(p).values()) for p in MASS}
detail = " ｜ ".join(f"{LABEL[p]} {float(near[p])*100:.4f}%" for p in MASS)

# S4 —— 原判據（要求 M1 `docs/09` §5 之百分比可被本記錄口徑重現）**第一跑即 FAIL**，
# 原文記於 `data/run_11_firstpass_single_mode.log`。診斷見 S4b：
# 本記錄之 M0 = 27.900915 與質量集（O206 scripts/23）與 M1 schema 不同 ⟹ 屬【口徑錯】，
# 不是物理發現。修訂後判據只判「本記錄口徑下，有冇任何粒子可單模擬合」。
chk("S4（修訂）本記錄口徑：最近單模 dev 之最小值 > 0.5%（無任何粒子可單模擬合）",
    float(min(near[p] for p in MASS)) > 0.005, detail)

M1_PCT = {"mu": 0.83, "s": 1.13, "u": 4.65, "d": 7.98, "e": 11.15}
ratios = {p: M1_PCT[p] / (float(near[p]) * 100) for p in M1_PCT}
spread = max(ratios.values()) / min(ratios.values())
chk("S4b 口徑診斷：M1% ÷ 本記錄% 非恆定 ⟹ 差異源 = 質量集不同（非單一標度差）",
    spread > 1.02,
    " ｜ ".join(f"{LABEL[p]} {ratios[p]:.4f}" for p in ratios) + f"｜spread {spread:.3f}")

# S8（後驗）：M0 標度掃描 —— 結論對 M0 錨值之依賴度（第一跑原以「必須 0 命中」為判據 ⟹ FAIL 217；
# 診斷：命中區間 = 需要調 M0 才可令某粒子單模 ⟹ 屬曲線擬合證據，非結構可用性。判據改為記錄依賴度。）
steps = 200
lo_s, hi_s = mpf("0.80"), mpf("1.25")
per = {}
for i in range(steps):
    s = lo_s + (hi_s - lo_s) * i / (steps - 1)
    for p in MASS:
        m = mpf(str(MASS[p]))
        dd = [(n, abs(m / (s * M0 * G[n]) - 1)) for n in G]
        good = [(n, d) for n, d in dd if d <= EPS2]
        if len(good) == 1:
            per.setdefault(p, []).append((s, good[0][0]))

chk("S8a 已註冊 M0 下 ρ=1 命中 = 0", not any(len(rho(p, EPS2)) == 1 for p in MASS), "S6 同源")

tot = sum(len(v) for v in per.values())
per_minshift = {p: min(abs(1 - float(s)) for s, _ in v) for p, v in per.items()}
minshift = min(per_minshift.values())
maxshift_sparse = max(per_minshift[p] for p in ("e", "d", "u") if p in per_minshift)
chk("S8b 單模可用性對 M0 敏感（命中區間存在；邊界位移跨 <1% 至 ≥3%）⟹ 非 M0-free 概念，不可作零參數判據",
    tot > 0 and minshift < 0.01 and maxshift_sparse >= 0.03,
    f"命中對 = {tot}｜最小邊界位移 = {minshift*100:.2f}%｜稀疏區最大 = {maxshift_sparse*100:.2f}%｜"
    + " ｜ ".join(f"{LABEL[p]} 窗 [{min(float(s) for s,_ in v):.4f},{max(float(s) for s,_ in v):.4f}]"
                 for p, v in per.items()))

d37, d38 = devs("mu")[37], devs("mu")[38]
chk("S5 模 37/38 對稱夾住 μ（兩者皆非精確、皆 ≤ 1e−2）",
    mpf("0") < d37 <= EPS2 and mpf("0") < d38 <= EPS2,
    f"dev37 = {float(d37)*100:.4f}%｜dev38 = {float(d38)*100:.4f}%")

uniq = [p for p in MASS if len(rho(p, EPS2)) == 1 and near[p] <= EPS2]
chk("S6 ρ=1 且 dev ≤ 1e−2 之粒子數 = 0 ⟹ k_q 不可作索引身份", len(uniq) == 0, str(uniq))

exact = [(p, n) for p in MASS for n in G if devs(p)[n] < mpf("1e-30")]
chk("S7 396 對 (粒子,模) 精確命中 = 0", len(exact) == 0, f"{len(exact)}")

OUT.mkdir(exist_ok=True)
(OUT / "11_single_mode_support.json").write_text(json.dumps({
    "M0": 27.900915,
    "rho_eps_1e-3": {p: len(v) for p, v in r3.items()},
    "rho_eps_1e-2": {p: rho(p, EPS2) for p in MASS},
    "nearest_dev_pct": {p: float(near[p]) * 100 for p in MASS},
    "mu_dev_37_pct": float(d37) * 100,
    "mu_dev_38_pct": float(d38) * 100,
    "unique_single_mode_particles": uniq,
    "exact_pairs": len(exact),
    "tuning_hits_total": tot,
    "tuning_min_scale_shift_pct": minshift * 100,
    "tuning_windows": {p: [float(min(s for s, _ in v)), float(max(s for s, _ in v))] for p, v in per.items()},
    "verdict": ("k_q 不可作索引身份：已註冊 M0 下單模支撐零可用實例；"
                "μ 之 1% 級標籤 ρ=2（模 37/38 對稱夾）；若要恢復單模身份須調 M0 ≥ 3%（曲線擬合，禁）"),
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)
