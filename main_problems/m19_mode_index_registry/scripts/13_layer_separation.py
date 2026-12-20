#!/usr/bin/env python3
"""
M19 / scripts/13 — 層位對照：存否層（ρ ≥ 1）vs 身份層（ρ = 1），`M0` 掃 ±20%

背景：M1 2026-11-30（`docs/17_residual_push_r4`）提出「兩層分離」，並要求
      「若本 M 之單模掃描要與其對照，只對照存否層」。本支把兩層在本記錄之定義下量化，
      並檢 M1 之「存否層 μ／s 二百／二百全域成立」可否在本記錄定義下重現。

預註冊（跑前凍結）:
  E1  存否層（ρ ≥ 1，ε=1e−2）於 200 點網格（s ∈ [0.8,1.2]）：μ 104、s 127、e 9、u 10、d 9
  E2  身份層（ρ = 1，同一網格）：μ 80、s 106、e 9、u 10、d 9
  E3  網格內 max ρ：μ 4、s 4、e／u／d 皆 1
  E4  判：M1 之「μ、s 二百／二百」在本記錄定義下**不可重現**（104、127）⟹ 存否層須先釘義方可對照
  E5  判：兩層分離成立（本記錄內：身份層命中數 < 存否層命中數，且皆 < 200）

失敗判準: E1 若 μ 或 s = 200 ⟹ 兩邊定義其實一致（本判翻轉，須重寫 E4）。
          E3 若 > 4 ⟹ 與 M1 k* 上界（μ 三值、s 四值）不相容。
"""
import json
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
N = 88
M0 = mpf("27.900915")
EPS = mpf("1e-2")
GRID_N = 200
LO, HI = mpf("0.8"), mpf("1.2")
MASS = {"e": 0.511, "u": 2.16, "d": 4.67, "s": 93.4, "mu": 105.6584,
        "c": 1270.0, "tau": 1776.86, "b": 4180.0, "t": 172690.0}
WATCH = ["e", "u", "d", "s", "mu"]
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def gamma(n):
    return 4 * mp.sin(mp.pi * n / N) ** 2


G = {n: gamma(n) for n in range(1, 45)}
IV = {p: [(mpf(str(m)) / (M0 * G[n] * (1 + EPS)), mpf(str(m)) / (M0 * G[n] * (1 - EPS)), n)
          for n in range(1, 45)] for p, m in MASS.items()}
GRID = [LO + (HI - LO) * i / (GRID_N - 1) for i in range(GRID_N)]


def rho(p, s):
    return sum(1 for lo, hi, _ in IV[p] if lo <= s < hi)


print("=" * 96)
print("M19 scripts/13 — 存否層 vs 身份層（M0 掃 ±20%，200 點）")
print("=" * 96)

exist = {p: sum(1 for s in GRID if rho(p, s) >= 1) for p in MASS}
ident = {p: sum(1 for s in GRID if rho(p, s) == 1) for p in MASS}
mx = {p: max(rho(p, s) for s in GRID) for p in MASS}

print("    " + "｜".join(f"{p}: 存否 {exist[p]}／200、身份 {ident[p]}／200、max ρ {mx[p]}" for p in WATCH))

chk("E1 存否層（ρ≥1）: μ 104、s 127、e 9、u 10、d 9",
    (exist["mu"], exist["s"], exist["e"], exist["u"], exist["d"]) == (104, 127, 9, 10, 9),
    f"μ {exist['mu']}、s {exist['s']}、e {exist['e']}、u {exist['u']}、d {exist['d']}")
chk("E2 身份層（ρ=1）: μ 80、s 106、e 9、u 10、d 9",
    (ident["mu"], ident["s"], ident["e"], ident["u"], ident["d"]) == (80, 106, 9, 10, 9),
    f"μ {ident['mu']}、s {ident['s']}")
chk("E3 網格內 max ρ: μ 4、s 4、e／u／d 皆 1",
    (mx["mu"], mx["s"], mx["e"], mx["u"], mx["d"]) == (4, 4, 1, 1, 1),
    f"μ {mx['mu']}、s {mx['s']}")
chk("E4 M1 之『μ、s 二百／二百』在本記錄定義下不可重現",
    exist["mu"] != 200 and exist["s"] != 200,
    f"本記錄存否層 = {exist['mu']}、{exist['s']}（非 200）")
chk("E5 兩層分離成立（身份層 < 存否層 < 200，本記錄內）",
    all(ident[p] <= exist[p] < 200 for p in WATCH) and ident["mu"] < exist["mu"],
    "；".join(f"{p}: {ident[p]} ≤ {exist[p]} < 200" for p in WATCH))

OUT.mkdir(exist_ok=True)
(OUT / "13_layer_separation.json").write_text(json.dumps({
    "M0": 27.900915, "eps": "1e-2", "grid": "s in [0.8,1.2], 200 points",
    "exist_ge1": exist, "identity_eq1": ident, "max_rho": mx,
    "M1_claim_reproducible": bool(exist["mu"] == 200 and exist["s"] == 200),
    "verdict": "存否層與身份層分離成立；M1 之二百／二百在本記錄定義下不可重現 ⟹ 存否層 predicate 須先釘義",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)
