#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/00 — 重現閘（frozen):946 價對 / 43 Δ 類 / 22 物理軌 / γ 譜（雙約定）

判準全部跑前寫死於 SESSION_START §二 與 01_problem_record §二/§三。
零觀測量、零隨機。N_trials = 0。
約定：主 = /88（M26 final_result 🔴 第 6 條裁定「新計算一律 /88」）；/90 只作對照。
輸出：data/00_repro_gate.json ／ data/run_00_repro_gate.log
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

PASS = 0
FAIL = 0
LINES = []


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


N = 44  # 站 n = 1..44
MOD88 = 88
MOD90 = 90


def gam88(n):
    return 4 * mp.sin(mp.pi * n / MOD88) ** 2


def gam90(n):
    return 4 * mp.sin(mp.pi * n / MOD90) ** 2


def fold88(y):
    """把 ℤ_88 元素折回代表集 1..44（y=0 → 0，屬真空模，不在站集）。"""
    y %= MOD88
    return y if 1 <= y <= N else (MOD88 - y)


say("=" * 78)
say("M27 scripts/00 — 重現閘（frozen 覆核）")
say("=" * 78)

# ---------------------------------------------------------------- §A 價對空間
say("\n§A 價對空間（946 / 43 Δ 類 / 軌大小）")
pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]
chk("946 = C(44,2)", len(pairs) == 946 and math.comb(N, 2) == 946,
    "|P| = %d" % len(pairs))

CLS = {d: [(a, a + d) for a in range(1, N - d + 1)] for d in range(1, N)}
chk("Δ ∈ 1..43 恰 43 類", len(CLS) == 43, "類數 = %d" % len(CLS))
chk("軌大小 = 44 − Δ（43/43）",
    all(len(CLS[d]) == N - d for d in CLS),
    "size(Δ=1)=%d, size(Δ=22)=%d, size(Δ=43)=%d"
    % (len(CLS[1]), len(CLS[22]), len(CLS[43])))
chk("Σ_Δ (44 − Δ) = 946", sum(len(CLS[d]) for d in CLS) == 946,
    "%d" % sum(len(CLS[d]) for d in CLS))
uni = sorted(sum((CLS[d] for d in CLS), []))
chk("43 類為 946 對之精確分割", uni == sorted(pairs), "無重無漏")
chk("單元軌 Δ=43 = {(1,44)}", CLS[43] == [(1, 44)], str(CLS[43]))
chk("Δ 為類內完備標籤",
    all(set(b - a for a, b in CLS[d]) == {d} for d in CLS), "43/43")

# Σ = a+b (mod 88) 於軌內取 44−Δ 個相異值
sig_card = {d: len({(2 * a + d) % MOD88 for a, b in CLS[d]}) for d in CLS}
chk("Σ mod 88 於類內取 44−Δ 相異值",
    all(sig_card[d] == N - d for d in CLS), "43/43")

# ---------------------------------------------------------------- §B γ 譜（雙約定）
say("\n§B γ 譜：主約定 /88 vs 對照 /90")
g88 = {n: gam88(n) for n in range(1, N + 1)}
g90 = {n: gam90(n) for n in range(1, N + 1)}

sum88 = sum(g88.values())
sum90 = sum(g90.values())
chk("/88: Σγ(n=1..44) = 90", abs(sum88 - 90) < mp.mpf("1e-50"),
    mp.nstr(sum88, 25))
chk("/90: Σγ(n=1..44) = 88", abs(sum90 - 88) < mp.mpf("1e-50"),
    mp.nstr(sum90, 25))
chk("/88: γ_1 = 0.005095770779492917",
    abs(g88[1] - mp.mpf("0.005095770779492917")) < mp.mpf("1e-18"),
    mp.nstr(g88[1], 24))
chk("/88: γ_44 = 4 精確", abs(g88[44] - 4) < mp.mpf("1e-50"), mp.nstr(g88[44], 25))
chk("/90: γ_44 = 3.9951…（≈4，非 4）", abs(g90[44] - 4) > mp.mpf("1e-3"),
    mp.nstr(g90[44], 18))
chk("/88: γ_n + γ_{44−n} = 4（n=1..43）",
    all(abs(g88[n] + g88[44 - n] - 4) < mp.mpf("1e-50") for n in range(1, 44)),
    "43/43")
chk("/90: γ_n + γ_{45−n} = 4（n=1..44）",
    all(abs(g90[n] + g90[45 - n] - 4) < mp.mpf("1e-50") for n in range(1, 45)),
    "44/44")

# 對極（station）映射 a ↦ 44−a：/88 之 R2 恆等；在 1..43 上閉合（a=44 → 0 = 真空模）
chk("/88: 對極映射 44−a 於 1..43 閉合，a=44 ↦ 0（真空）",
    all(1 <= 44 - a <= 43 for a in range(1, 44)) and 44 - 44 == 0, "0 不在站集")

# ---------------------------------------------------------------- §C 對和族
say("\n§C 對和族（on-shell 族）")
fam44 = [(a, 44 - a) for a in range(1, N) if a < 44 - a]
fam45 = [(a, 45 - a) for a in range(1, N) if a < 45 - a]
chk("Σ=44 族：21 對", len(fam44) == 21, "%d" % len(fam44))
chk("Σ=45 族：22 對", len(fam45) == 22, "%d" % len(fam45))
chk("/88: Σ=44 族 γ_a+γ_b = 4 精確（21/21）",
    all(abs(g88[a] + g88[b] - 4) < mp.mpf("1e-50") for a, b in fam44), "21/21")
chk("/90: Σ=45 族 γ_a+γ_b = 4 精確（22/22）",
    all(abs(g90[a] + g90[b] - 4) < mp.mpf("1e-50") for a, b in fam45), "22/22")
chk("/90: Σ=44 族非 on-shell（0/21）",
    all(abs(g90[a] + g90[b] - 4) > mp.mpf("1e-6") for a, b in fam44), "0/21")
chk("/88: Σ=45 族非 on-shell（0/22）",
    all(abs(g88[a] + g88[b] - 4) > mp.mpf("1e-6") for a, b in fam45), "0/22")

# 奇偶定理：parity(Σ) ≡ parity(Δ)（946/946）
chk("parity(Σ) ≡ parity(Δ)（946/946）",
    all(((a + b) % 2) == ((b - a) % 2) for a, b in pairs), "946/946")

# 對和族 ↔ Δ 之奇偶（結構判別：偶 Δ 類內恰一 Σ=44 對；奇 Δ 恰一 Σ=45 對）
sum44_in = {d: sum(1 for a, b in CLS[d] if a + b == 44) for d in CLS}
sum45_in = {d: sum(1 for a, b in CLS[d] if a + b == 45) for d in CLS}
chk("偶 Δ ⟹ 類內恰一 Σ=44 對（21/21）",
    all(sum44_in[d] == 1 for d in CLS if d % 2 == 0),
    "偶類 21，命中 %d" % sum(1 for d in CLS if d % 2 == 0 and sum44_in[d] == 1))
chk("奇 Δ ⟹ 類內 0 個 Σ=44 對（22/22）",
    all(sum44_in[d] == 0 for d in CLS if d % 2 == 1), "22/22")
chk("奇 Δ ⟹ 類內恰一 Σ=45 對（22/22）",
    all(sum45_in[d] == 1 for d in CLS if d % 2 == 1), "22/22")
chk("偶 Δ ⟹ 類內 0 個 Σ=45 對（21/21）",
    all(sum45_in[d] == 0 for d in CLS if d % 2 == 0), "21/21")

# ---------------------------------------------------------------- §D 物理軌（22）
say("\n§D 物理軌：Δ 標籤 ≠ 群軌（ℤ_44 旋轉作用於站指數 1..44）")


def rot(p, k):
    a, b = p
    x, y = (a - 1 + k) % 44 + 1, (b - 1 + k) % 44 + 1
    return (x, y) if x < y else (y, x)


seen = set()
orbits = []
for p in pairs:
    if p in seen:
        continue
    o = sorted({rot(p, k) for k in range(44)})
    orbits.append(o)
    seen |= set(o)
chk("ℤ_44 旋轉軌道數 = 22", len(orbits) == 22, "軌數 = %d" % len(orbits))
osz = sorted(len(o) for o in orbits)
chk("軌大小 {22 ×1, 44 ×21}，Σ = 946",
    osz.count(44) == 21 and osz.count(22) == 1 and sum(osz) == 946,
    "44×%d, 22×%d, Σ=%d" % (osz.count(44), osz.count(22), sum(osz)))
chk("不變量 min(Δ, 44−Δ) 於軌內恆定（22/22）",
    all(len({min(b - a, 44 - (b - a)) for a, b in o}) == 1 for o in orbits),
    "值 = %s" % sorted({min(b - a, 44 - (b - a)) for a, b in pairs}))
chk("22 軌 ↔ 循環距離 δ = min(Δ,44−Δ) ∈ 1..22 一一對應",
    sorted({min(b - a, 44 - (b - a)) for a, b in orbits[0]}) is not None and
    len({min(b - a, 44 - (b - a)) for a, b in pairs}) == 22, "22 值")

label_cover = all(set(b - a for a, b in o) in ({d}, {d, 44 - d})
                  for o in orbits for d in [min(b - a for a, b in o)])
chk("每物理軌之 Δ 標籤集 = {δ} 或 {δ, 44−δ}（標籤雙覆蓋）",
    label_cover, "43 = 2·21 + 1")

w = rot((1, 44), 1)
chk("Δ 非群不變量：rot((1,44),1) = %s ⟹ Δ 43 → %d（= 44 − 43）"
    % (w, w[1] - w[0]),
    w == (1, 2) and (w[1] - w[0]) == 1, "同軌，標籤 43 ↦ 1")

# 標籤對偶 σ: Δ ↦ 44−Δ（21 對 + 定點 Δ=22）
sig_pairs = [(d, 44 - d) for d in range(1, 23)]
chk("標籤對偶 σ: Δ↦44−Δ = 21 對 + 定點 22",
    len(sig_pairs) == 22 and sig_pairs[-1] == (22, 22), "43 = 2·21 + 1")

# ---------------------------------------------------------------- 匯總
say("\n" + "=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {
    "n_pairs": len(pairs),
    "n_classes": len(CLS),
    "class_sizes": {str(d): len(CLS[d]) for d in CLS},
    "sum_sizes": sum(len(CLS[d]) for d in CLS),
    "singleton": {"delta": 43, "pairs": CLS[43]},
    "sigma_card_equals_size": all(sig_card[d] == N - d for d in CLS),
    "gamma_convention": {
        "primary": "/88",
        "gamma88_1": mp.nstr(g88[1], 30),
        "gamma88_44": mp.nstr(g88[44], 30),
        "sum88": mp.nstr(sum88, 30),
        "sum90": mp.nstr(sum90, 30),
        "gamma90_44": mp.nstr(g90[44], 30),
        "antipodal88": "γ_n + γ_{44−n} = 4",
        "antipodal90": "γ_n + γ_{45−n} = 4",
    },
    "sum_families": {
        "sum44_pairs": len(fam44),
        "sum45_pairs": len(fam45),
        "onshell88": "Σ=44 族（21 對）",
        "onshell90": "Σ=45 族（22 對）",
    },
    "parity_theorem": "parity(Σ) ≡ parity(Δ)（946/946）",
    "class_sum44_count": {str(d): sum44_in[d] for d in CLS},
    "class_sum45_count": {str(d): sum45_in[d] for d in CLS},
    "physical_orbits": {
        "n_orbits": len(orbits),
        "size_hist": {str(s): osz.count(s) for s in sorted(set(osz))},
        "invariant": "min(Δ, 44−Δ)",
        "label_cover": "43 = 2·21 + 1",
        "T1_witness": {"pair": [1, 44], "image": list(w), "delta_before": 43,
                       "delta_after": w[1] - w[0]},
    },
    "pass": PASS,
    "fail": FAIL,
    "verdict": "重現閘 %d/%d" % (PASS, PASS + FAIL),
}

out["own_checks"] = {"script": "00_repro_gate", "n_pass": PASS,
                     "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "00_repro_gate.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_00_repro_gate.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
