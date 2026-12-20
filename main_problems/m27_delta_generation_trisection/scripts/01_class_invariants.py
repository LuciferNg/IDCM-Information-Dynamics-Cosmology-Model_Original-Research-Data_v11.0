#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/01 — R1：結構量清單（43 Δ 類上之全部可定義結構量）

R1（SESSION_START §二）：列結構量清單（δ 22 值｜σ∈{−90,0,90}｜16 遮罩｜γ 和｜對極）
本腳本把清單分兩層：
  L1「類上可定義」= 973 類之函數（可直接計算，無需指派）       ⟹ 逐類核值
  L2「類上不可定義」= 活在別層之物件（22 δ 值 / 3 σ / 16 遮罩）⟹ 需指定映射 = M14 §四十三 ill-posed（禁區）
判準跑前寫死：任一 L1 量於任一 mod-3 類內出現變異 ⟹ NA1 失敗 ⟹ 三分解零信息。
零觀測量、零隨機。dps = 60。輸出 data/01_class_invariants.json + log。
"""
import json
import math
import os
import sys

import mpmath as mp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

LINES = []
PASS = 0
FAIL = 0
TOL = mp.mpf("1e-40")


def say(s=""):
    LINES.append(s)
    print(s)


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-56s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-56s %s" % (name, detail))
    return bool(cond)


N = 44
DELTAS = list(range(1, N))          # 1..43
S42 = list(range(1, 43))            # 42 = 43 軌 ∖ 單元軌（Δ=43）


def gam88(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


def gam90(n):
    return 4 * mp.sin(mp.pi * n / 90) ** 2


g88 = {n: gam88(n) for n in range(1, N + 1)}
g90 = {n: gam90(n) for n in range(1, N + 1)}

CLS = {d: [(a, a + d) for a in range(1, N - d + 1)] for d in DELTAS}


def dirichlet_sum_cos(m, n, mod):
    """Σ_{a=m}^{n} cos(2πa/mod) 之精確 Dirichlet 核閉式。"""
    s = mp.sin(mp.pi / mod)
    return (mp.sin((n + mp.mpf(1) / 2) * 2 * mp.pi / mod)
            - mp.sin((m - mp.mpf(1) / 2) * 2 * mp.pi / mod)) / (2 * s)


# ---- in-shell（γ_a ± γ_b = γ_m）計數（docs/12: 64/946） ----
def nshell(gam):
    tot = 0
    per = {}
    for d in DELTAS:
        c = 0
        for a, b in CLS[d]:
            hit = False
            for m in range(1, N + 1):
                if abs(gam[a] + gam[b] - gam[m]) < TOL or abs(abs(gam[a] - gam[b]) - gam[m]) < TOL:
                    hit = True
                    break
            if hit:
                c += 1
        per[d] = c
        tot += c
    return tot, per


say("=" * 78)
say("M27 scripts/01 — R1 結構量清單")
say("=" * 78)

# ---------------------------------------------------------------- L1 類上可定義
say("\n§A L1：43 Δ 類上可直接定義之結構量（無需任何指派）")

Q = {}
Q["Δ"] = {d: mp.mpf(d) for d in DELTAS}
Q["w=44−Δ（軌大小）"] = {d: mp.mpf(N - d) for d in DELTAS}
Q["δ=min(Δ,44−Δ)（循環距離/物理軌）"] = {d: mp.mpf(min(d, N - d)) for d in DELTAS}
Q["parity(Δ)"] = {d: mp.mpf(d % 2) for d in DELTAS}
Q["Σ_min=Δ+2"] = {d: mp.mpf(d + 2) for d in DELTAS}
Q["Σ_max=88−Δ"] = {d: mp.mpf(88 - d) for d in DELTAS}
Q["Σ_card=w"] = {d: mp.mpf(N - d) for d in DELTAS}
Q["n(Σ=44)（on-shell /88）"] = {d: mp.mpf(1 if d % 2 == 0 else 0) for d in DELTAS}
Q["n(Σ=45)（on-shell /90）"] = {d: mp.mpf(1 if d % 2 == 1 else 0) for d in DELTAS}
Q["G88=Σ(γ_a+γ_b)"] = {d: sum(g88[a] + g88[b] for a, b in CLS[d]) for d in DELTAS}
Q["G90=Σ(γ_a+γ_b)"] = {d: sum(g90[a] + g90[b] for a, b in CLS[d]) for d in DELTAS}
Q["γ_min(類內)"] = {d: min(g88[a] for a, b in CLS[d]) for d in DELTAS}
Q["γ_max(類內)"] = {d: max(g88[b] for a, b in CLS[d]) for d in DELTAS}
Q["Δ mod 3"] = {d: mp.mpf(d % 3) for d in DELTAS}

# G88 之精確 Dirichlet 閉式覆核
g88_closed = {}
for d in DELTAS:
    w = N - d
    g88_closed[d] = 4 * w - 2 * (dirichlet_sum_cos(1, w, 88) + dirichlet_sum_cos(d + 1, d + w, 88))
maxdev = max(abs(g88_closed[d] - Q["G88=Σ(γ_a+γ_b)"][d]) for d in DELTAS)
chk("G88 之 Dirichlet 閉式與直接求和一致", maxdev < TOL,
    "max dev %s" % mp.nstr(maxdev, 6))

# in-shell
tot88, per88 = nshell(g88)
tot90, per90 = nshell(g90)
chk("in-shell（γ_a±γ_b=γ_m）總數：/88 vs /90", tot88 == 64,
    "/88 %d/946（= docs/12 之 64）｜/90 %d/946" % (tot88, tot90))
Q["in-shell 族數（/90）"] = {d: mp.mpf(per90[d]) for d in DELTAS}
Q["in-shell 族數（/88）"] = {d: mp.mpf(per88[d]) for d in DELTAS}

say("  Δ : " + " ".join("%3d" % d for d in DELTAS))
for name, q in Q.items():
    if name in ("G88=Σ(γ_a+γ_b)", "G90=Σ(γ_a+γ_b)", "γ_min(類內)", "γ_max(類內)"):
        say("  %-32s [數值譜，43 值全異，見 JSON]" % name)
    else:
        say("  %-32s " % name + " ".join("%3d" % int(q[d]) for d in DELTAS))

# 每量之 level-set 數
modcls = {r: [d for d in S42 if d % 3 == r] for r in (0, 1, 2)}
say("\n§B 每量之 level-set 數（誘導分割之基數；level=1 ⟹ 退化不變量，零分辨力）")
lev = {}
for name, q in Q.items():
    vals = [mp.nstr(q[d], 30) for d in DELTAS]
    lev[name] = len(set(vals))
    say("  %-32s level sets = %3d %s" % (name, lev[name],
                                         "⚪ 退化" if lev[name] == 1 else ""))
mod3_part = {frozenset(modcls[r]) for r in (0, 1, 2)}
induced = {}
for name, q in Q.items():
    groups = {}
    for d in S42:
        groups.setdefault(mp.nstr(q[d], 30), set()).add(d)
    induced[name] = groups
eq_mod3 = [n for n, g in induced.items()
           if len(g) == 3 and {frozenset(v) for v in g.values()} == mod3_part]
chk("42 上無任何 L1 量誘導『恰好 mod-3 14/14/14』之分割（除殘差映射）",
    eq_mod3 == ["Δ mod 3"], "命中 = %s" % eq_mod3)
three_val = [n for n in lev if lev[n] == 3]
chk("3 元 level 量只有 Δ mod 3 屬類恆定；其餘 3 元量類內變異",
    all(n == "Δ mod 3" or not all(
        len({mp.nstr(Q[n][d], 30) for d in modcls[r]}) == 1 for r in (0, 1, 2))
        for n in three_val),
    "level=3 者 = %s" % three_val)

# ---------------------------------------------------------------- L2 類上不可定義
say("\n§C L2：活在別層之結構量（需指定映射 ⟹ 禁區）")
L2 = [
    ("δ 之 22 值（M14 §三十二，6-池枚舉規則）", 22, "池 P（6 元素）層；Δ 類 43 ⟹ 22 vs 43 無典範映射"),
    ("σ ∈ {−90,0,90}（四腿遮罩簽名，§45.5）", 3, "四腿頂點層；Δ 類無頂點身份"),
    ("16 遮罩（§三十五／§45.5）", 16, "四腿遮罩層；16 vs 43 基數不合"),
    ("γ 和（946 對逐對）", 946, "逐對層；類內 44−Δ 個值（非類常數）"),
    ("對極 γ_n+γ_{44−n}=4（R2 恆等）", 1, "station 層恆等，於 Δ 類上恆真 ⟹ 零分辨力"),
]
for nm, card, why in L2:
    say("  ⚪ %-40s 基數 %4d｜%s" % (nm, card, why))
say("  ⟹ L2 各項要成為『類常數』必先造 Δ → (δ/σ/遮罩) 之指派；")
say("     該指派 = M14 §四十三 已判 ill-posed（43 vs 44、Aut(H)={e}、散佈 1.4548 數量級）")
say("     ⟹ 依禁區『✗ 站指派』，L2 不得用作類不變量。")

# ---------------------------------------------------------------- mod-3 恆定性
say("\n§D R2：逐 mod-3 類核恆定（NA1 判準）")
modcls = {r: [d for d in S42 if d % 3 == r] for r in (0, 1, 2)}
for r in (0, 1, 2):
    say("  class %d mod 3：%d 個 Δ = %s" % (r, len(modcls[r]), modcls[r]))

rows = []
for name, q in Q.items():
    const = {}
    sep = {}
    for r in (0, 1, 2):
        vals = {mp.nstr(q[d], 30) for d in modcls[r]}
        const[r] = (len(vals) == 1)
        sep[r] = next(iter(vals)) if len(vals) == 1 else "≠"
    rows.append((name, const, sep))

say("  %-32s %s" % ("量", "  c0  c1  c2   全類恆定"))
for name, const, sep in rows:
    allc = all(const.values())
    say("  %-32s %s %s %s   %s"
        % (name, " ✅ " if const[0] else " 🔴 ", " ✅ " if const[1] else " 🔴 ",
           " ✅ " if const[2] else " 🔴 ", "✅ 恆定" if allc else "🔴 有變異"))

all_const = [name for name, const, sep in rows if all(const.values()) and lev[name] > 1]
chk("NA1：非退化且於 mod-3 三類內恆定者", all_const == ["Δ mod 3"],
    "恆定者 = %s ⟹ 只有殘差映射本身（算術）" % all_const)

# 3-週期性（label 層函數 Q(Δ)=Q(Δ+3)；另報告非退化者）
say("\n§E 3-週期性檢定（Q(Δ)=Q(Δ+3)，非退化者才具分辨力）")
per3 = {}
for name, q in Q.items():
    ok = all(abs(q[d] - q[d + 3]) < TOL for d in range(1, 41))
    per3[name] = ok
    say("  %-32s 3-週期 = %s%s" % (name, "✅" if ok else "🔴",
                                   "（退化，無分辨力）" if lev[name] == 1 else ""))
per3_nd = [n for n in per3 if per3[n] and lev[n] > 1]
chk("除 Δ mod 3 外無任何非退化量為 3-週期", per3_nd == ["Δ mod 3"],
    "3-週期非退化者 = %s" % per3_nd)

# ---------------------------------------------------------------- 匯總
say("\n" + "=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {
    "R1_L1": {n: {str(d): mp.nstr(Q[n][d], 30) for d in DELTAS} for n in Q},
    "R1_L1_level_sets": lev,
    "R1_L2_offlayer": [{"name": n, "card": c, "why": w} for n, c, w in L2],
    "mod3_classes": {str(r): modcls[r] for r in (0, 1, 2)},
    "constancy": {n: {str(r): const[r] for r in (0, 1, 2)} for n, const, sep in rows},
    "period3": per3,
    "inshell_totals": {"gamma88": tot88, "gamma90": tot90},
    "G88_dirichlet_maxdev": mp.nstr(maxdev, 8),
    "pass": PASS,
    "fail": FAIL,
}

out["own_checks"] = {"script": "01_class_invariants", "n_pass": PASS,
                     "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "01_class_invariants.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_01_class_invariants.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
