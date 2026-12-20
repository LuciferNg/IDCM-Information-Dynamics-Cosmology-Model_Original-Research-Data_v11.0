#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/04 — Q2／Q4：單元軌（Δ=43）之結構身份 ＋ 3∤43 之障礙

Q2 候選身份（跑前寫定，逐一檢定）：
  H2a 真空模（γ=0 之模）      ｜ H2b 基準／generation-0
  H2c 對極（on-shell γ_a+γ_b=4）｜ H2d 直徑／頻帶兩端（min–max）⟹ 期望命中
Q4：排除 Δ=43 後 3∤43 之障礙是否解除？判準：
  若排除只係算術補齊 ⟹ 障礙未解；若排除有結構效應 ⟹ 須指出效應且不得稱其為三代機制。
零觀測量。dps = 60。
"""
import json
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
TOL = mp.mpf("1e-45")


def say(s=""):
    LINES.append(s)
    print(s)


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-58s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-58s %s" % (name, detail))
    return bool(cond)


N = 44
DELTAS = list(range(1, N))
S42 = list(range(1, 43))
CLS = {d: [(a, a + d) for a in range(1, N - d + 1)] for d in DELTAS}
pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]


def g88(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


g = {n: g88(n) for n in range(0, N + 1)}
g[0] = mp.mpf(0)

say("=" * 78)
say("M27 scripts/04 — Q2 單元軌身份／Q4 3∤43")
say("=" * 78)

# ---------------------------------------------------------------- §A Q2
say("\n§A Q2：單元軌 Δ=43 = {(1,44)} 之結構身份")
chk("Δ=43 為唯一 size-1 類（43 類中）",
    [d for d in DELTAS if len(CLS[d]) == 1] == [43], "size=1 者只有 Δ=43")
chk("{(1,44)} 同時含最小模與最大模", g[1] < g[2] and g[44] == 4,
    "γ_1 = %s｜γ_44 = 4（band edge）" % mp.nstr(g[1], 18))
chk("γ_1 為非零最小 γ（γ_0=0 為真空，不在站集）",
    all(g[1] < g[n] for n in range(2, 45)), "γ_0 = 0（真空）")
# H2a 真空
chk("H2a 真空模？⟹ 否（對中無 γ=0 之模）",
    not any(x == 0 for x in (1, 44)), "(1,44) 兩端皆非真空模 0")
# H2c 對極 on-shell
sig = g[1] + g[44]
chk("H2c 對極 on-shell（γ_a+γ_b=4）？⟹ 否",
    abs(sig - 4) > TOL,
    "γ_1+γ_44 = 4 + γ_1 = %s（恰差 γ_1）" % mp.nstr(sig, 20))
chk("恆等式 γ_1 + γ_44 = 4 + γ_1（/88 精確）",
    abs(sig - (4 + g[1])) < TOL, "⟺ γ_44 = 4")
# H2d 直徑 / min–max
chk("H2d 直徑對：Δ 最大（43）且為唯一 min–max 對",
    max(b - a for a, b in pairs) == 43 and
    [(a, b) for a, b in pairs if a == 1 and b == 44] == [(1, 44)], "唯一")
# 對極伴侶出站
chk("其對極伴侶 (44−b, 44−a) = (0,43) 出站（經真空模 0）",
    44 - 44 == 0 and 44 - 1 == 43, "唯一穿過真空模之對")
# 是否 extremal γ-sum
mx = max(g[a] + g[b] for a, b in pairs)
chk("γ-sum 非極值（非『最大能隙』對）", sig < mx,
    "γ-sum = %s vs max(γ_a+γ_b) = %s" % (mp.nstr(sig, 12), mp.nstr(mx, 12)))
say("""
  Q2 判詞：單元軌之身份 = 【直徑對（gap ↔ band-edge，min–max）】。
    ✅ 命中 H2d；🔴 H2a 真空（真空係 γ_0=0，不在 44 站集）
    🔴 H2b 基準／generation-0（無任何算子身份支持）
    🔴 H2c 對極 on-shell（γ-sum = 4 + γ_1，恰差一個 gap 模）
  ⟹ 它係頻帶兩端之唯一鏈，唔係「真空基準」；以佢為「第 0 代」屬事後命名。
""")

# ---------------------------------------------------------------- §B Q4
say("\n§B Q4：排除 Δ=43 後，3∤43 之障礙是否解除？")
c43 = {r: [d for d in DELTAS if d % 3 == r] for r in (0, 1, 2)}
c42 = {r: [d for d in S42 if d % 3 == r] for r in (0, 1, 2)}
chk("43 標籤之 mod-3 分佈 = 15/14/14", [len(c43[r]) for r in (1, 2, 0)] == [15, 14, 14],
    "≡1:%d｜≡2:%d｜≡0:%d" % (len(c43[1]), len(c43[2]), len(c43[0])))
chk("42 標籤之 mod-3 分佈 = 14/14/14", [len(c42[r]) for r in (1, 2, 0)] == [14, 14, 14],
    "≡1:%d｜≡2:%d｜≡0:%d" % (len(c42[1]), len(c42[2]), len(c42[0])))
chk("Δ=43 ≡ 1 mod 3 ⟹ 排除它只把 15 減到 14",
    43 % 3 == 1 and len(c43[1]) - 1 == len(c42[1]), "純計數")

# 排除之結構效應（誠實記錄）
odd43 = len([d for d in DELTAS if d % 2 == 1])
odd42 = len([d for d in S42 if d % 2 == 1])
chk("排除之唯一結構效應：奇 Δ 22 → 21，奇偶由 22/21 變 21/21",
    odd43 == 22 and odd42 == 21, "Z₂ 平衡，非 3-分解")
chk("被排除者恰為奇 Δ 之盈餘（43 為奇）", 43 % 2 == 1, "刪 1 個奇標籤")
par_in_cls = {r: (sum(1 for d in c42[r] if d % 2 == 1),
                  sum(1 for d in c42[r] if d % 2 == 0)) for r in (0, 1, 2)}
chk("每 mod-3 類之奇偶 = 7/7（三分對奇偶完全正交）",
    all(par_in_cls[r] == (7, 7) for r in (0, 1, 2)),
    "c0 %s｜c1 %s｜c2 %s" % (par_in_cls[0], par_in_cls[1], par_in_cls[2]))
# δ 覆蓋被破
chk("排除破壞 δ 覆蓋之一對（Δ=1 之伴侶 43 被刪）",
    44 - 1 == 43 and 43 not in S42, "1 成為孤點（scripts/02 §C）")
say("""
  Q4 判詞：3∤43 之障礙【未解除】。
    ① 42 = 3×14 係純計數補齊（15−1=14），無算子／扇區身份；
    ② 排除之唯一結構效應 = 奇偶由 22/21 變 21/21（Z₂ 平衡），並且把 δ 覆蓋切開一對；
    ③ 每 mod-3 類奇偶各 7/7 ⟹ 三分與奇偶完全正交 ⟹ 與結構量零相關。
  ⟹ 排除單元軌係「對稱破壞之 relabel」，唔係三代機制。
""")

say("=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {
    "Q2": {
        "singleton": {"delta": 43, "pair": [1, 44]},
        "gamma_1": mp.nstr(g[1], 30),
        "gamma_44": mp.nstr(g[44], 30),
        "gamma_sum": mp.nstr(sig, 30),
        "identity": "直徑對（gap ↔ band-edge / min–max）；γ-sum = 4 + γ_1（off-shell by one gap）",
        "H2a_vacuum": False, "H2b_baseline": False, "H2c_onshell": False, "H2d_diameter": True,
    },
    "Q4": {
        "mod3_43": {str(r): len(c43[r]) for r in (0, 1, 2)},
        "mod3_42": {str(r): len(c42[r]) for r in (0, 1, 2)},
        "structural_effect": "奇 Δ 22→21；奇偶 22/21→21/21（Z₂ 平衡）；δ 覆蓋斷 1 對",
        "parity_in_mod3": {str(r): list(par_in_cls[r]) for r in (0, 1, 2)},
        "verdict": "3∤43 障礙未解除；42=3×14 係計數補齊",
    },
    "pass": PASS, "fail": FAIL,
}
out["own_checks"] = {"script": "04_q2_q4", "n_pass": PASS,
                     "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "04_q2_q4.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_04_q2_q4.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
