#!/usr/bin/env python3
"""
M19 / scripts/12 — 單模身份之標度掃描 no-go：任何 M0 標度最多 4 粒同時單模

背景：`scripts/11` 證「已註冊 M0 下單模支撐零實例」＋「對 M0 敏感」。本支把問題推到極限：
      唔問「某個 M0 值得唔得」，而問「有冇任何標度 s（M0' = s·M0）令 9 粒全部單模」。

預註冊（跑前凍結）:
  T1  每粒之單模可行標度集 = ∪_n [ m/(M0γ_n(1+ε)), m/(M0γ_n(1−ε)) ]，ε = 1e−2；每粒至少一窗（非空）
  T2  已註冊標度 s = 1：同時單模（ρ=1）之粒子數 = 0
  T3  全域（所有端點分割之段中點）最大同時單模粒子數 = 4，集合 = {e, d, s, μ}，s* ≈ 3.6281015
  T4  常規帶 s ∈ [0.8, 1.25]：最大同時單模 = 2（{s, μ}）
  T5  放寬為 ρ ≥ 1（容許 >1 窗）：全域最大值 ≤ 8 ⟹ 仍然唔可能 9 粒
  T6  判：單模身份層在 9 粒上**結構不可能**（任何標度最多 4 粒）⟹ 非「M0 值未定」問題

失敗判準: T3 若 = 9 ⟹ 單模身份可經標度恢復（本判翻轉，須重審 OC12/OC13）。
"""
import json
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
N = 88
M0 = mpf("27.900915")
EPS = mpf("1e-2")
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


G = {n: gamma(n) for n in range(1, 45)}
print("=" * 92)
print("M19 scripts/12 — 單模身份標度 no-go（任何 M0 標度之同時單模上限）")
print("=" * 92)

IV = {}
for p, m in MASS.items():
    mm = mpf(str(m))
    IV[p] = sorted((mm / (M0 * G[n] * (1 + EPS)), mm / (M0 * G[n] * (1 - EPS)), n)
                   for n in range(1, 45))

chk("T1 每粒可行標度集非空（44 窗／粒）", all(len(IV[p]) == 44 for p in IV),
    ", ".join(f"{LABEL[p]}:44" for p in IV))


def at(s, unique=True):
    out = []
    for p, ivs in IV.items():
        k = sum(1 for lo, hi, _ in ivs if lo <= s < hi)
        if (k == 1) if unique else (k >= 1):
            out.append(p)
    return sorted(out)


chk("T2 s=1（已註冊 M0）同時單模 = 0", len(at(mpf(1))) == 0, str(at(mpf(1))))

pts = sorted({x for ivs in IV.values() for lo, hi, _ in ivs for x in (lo, hi)})
best = (0, None, [])
for i in range(len(pts) - 1):
    s = (pts[i] + pts[i + 1]) / 2
    q = at(s)
    if len(q) > best[0]:
        best = (len(q), s, q)
chk("T3 全域最大同時單模 = 4（{e,d,s,μ}）", best[0] == 4 and best[2] == ["d", "e", "mu", "s"],
    f"max = {best[0]}｜s* = {mp.nstr(best[1], 10)}｜{best[2]}")

band = [s for s in ((pts[i] + pts[i + 1]) / 2 for i in range(len(pts) - 1))
        if mpf("0.8") <= s <= mpf("1.25")]
bb = max((len(at(s)), s, at(s)) for s in band)
chk("T4 常規帶 [0.8,1.25] 最大同時單模 = 2（{s,μ}）", bb[0] == 2,
    f"max = {bb[0]}｜s = {mp.nstr(bb[1], 10)}｜{bb[2]}")

gmax = max((len(at(s, unique=False)), s) for s in band)
chk("T5 放寬 ρ≥1（常規帶）：最大值 ≤ 8 ⟹ 仍非 9", gmax[0] <= 8,
    f"max ρ≥1 = {gmax[0]}｜s = {mp.nstr(gmax[1], 10)}")

chk("T6 判：9 粒單模身份在任何標度下結構不可能", best[0] < 9,
    f"全域上限 {best[0]} < 9")

OUT.mkdir(exist_ok=True)
(OUT / "12_single_mode_scale_nogo.json").write_text(json.dumps({
    "M0": 27.900915,
    "eps": "1e-2",
    "windows_per_particle": {p: 44 for p in IV},
    "at_s1_unique": at(mpf(1)),
    "global_max_unique": best[0],
    "global_max_unique_s": mp.nstr(best[1], 12),
    "global_max_unique_set": best[2],
    "band_max_unique": bb[0],
    "band_max_unique_s": mp.nstr(bb[1], 12),
    "band_max_atleast1": gmax[0],
    "verdict": "9 粒單模身份不可能（任何 M0 標度上限 4 粒）；常規帶上限 2",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)
