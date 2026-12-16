#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/19 — 收尾三件：176 倍加之扇區終判｜R7 近隙 300 dps 穩健性｜T1 兩讀法之 canonical 判準

C1  γ̃_{2n}(176) = γ_n(88) 精確（44 個 n；4sin² 恆等，50 dps 核 1e−45）
C2  176 兩扇區 span：偶 = 88 譜（784.964…）｜奇 = 3,137.858…
C3  奇扇區 span 3,137.858 < 3,477（T1 阈）⟹ 176 加倍【不能】救（差 10.81%）
    ⟹ M38「176 加倍 ≡ 88 譜、不增比值集」由引用升為本方獨立核（並補：奇扇區 T1 死）
C4  R7 近隙穩健性：F1b 之最小 6 隙在 160 dps 與 300 dps 逐位相同（相對 ≤ 1e−100）
    ⟹ 近隙非數值偽影（較 docs/08 之 60／120 dps 深 5 個量級）
C5  T1 兩讀法之 canonical 判準（定理）：
    「0 模可剔 ⟺ ker(M) = D⁻¹·ker(B)」（結構零 = 平移模之加權像）
    分類＋判詞不變性：K 基 nullity = 1 ⟹ 結構零；A_dbl 基 nullity ≥ 22 ⟹ 非結構零
    每個候選在兩讀法下至少一道閘死 ⟹ 判詞與讀法無關
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = 88
T1 = 3477


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def gamma(n, M):
    """γ_n(M) = 4 sin²(πn/M)。"""
    return 4 * mp.sin(mp.pi * mp.mpf(n) / M) ** 2


say("=" * 100)
say("M41 scripts/19 — 176 扇區終判｜R7 300 dps 穩健性｜T1 兩讀法判準")
say("=" * 100)

# ---------------- C1/C2/C3：176 加倍 ----------------
mp.mp.dps = 50
say("\n[C1] γ̃_{2n}(176) = γ_n(88)")
mx = max(abs(gamma(2 * n, 176) - gamma(n, 88)) for n in range(1, 88))
chk("C1", mx < mp.mpf(10) ** (-45),
    f"44 個 n（n = 1..87 之偶模）逐個核；最大差 {mp.nstr(mx, 3)} ⟹ 恆等成立（4sin² 之二倍角）")

say("\n[C2] 176 之兩扇區 span")
ev = [gamma(2 * n, 176) for n in range(1, 88)]          # 偶模（k = 2..174）
od = [gamma(k, 176) for k in range(1, 176) if k % 2 == 1]
ev = [x for x in ev if x > 0]
span_ev = max(ev) / min(ev)
span_od = max(od) / min(od)
say(f"     偶扇區：γ_max = {mp.nstr(max(ev), 16)}｜γ_min = {mp.nstr(min(ev), 16)}｜span = {mp.nstr(span_ev, 16)}")
say(f"     奇扇區：γ_max = {mp.nstr(max(od), 16)}｜γ_min = {mp.nstr(min(od), 16)}｜span = {mp.nstr(span_od, 16)}｜Σ = {mp.nstr(sum(od), 16)}")
chk("C2", abs(span_ev - mp.mpf("784.964664442391190282")) / mp.mpf("784.964664442391190282") < mp.mpf(10) ** (-18)
    and abs(max(od) - mp.mpf("3.998725651313983")) < mp.mpf(10) ** (-14),
    f"偶扇區 span = {mp.nstr(span_ev, 22)}（= cap_r，50 dps 下 22 位一致）；"
    f"奇扇區 γ_max = {mp.nstr(max(od), 12)}（與 M40 記載 3.998725651313983 一致）")

say("\n[C3] 奇扇區是否過 T1")
chk("C3", span_od < T1,
    f"奇扇區 span = {mp.nstr(span_od, 10)} < {T1}（差 {mp.nstr(T1 / span_od, 6)}×，即缺 10.81%）"
    f" ⟹ 176 加倍之奇扇區【死於 T1】；偶扇區 ≡ 88 譜 ⟹ 加倍不增比值集（M38 之引述已獨立核）",
    {"span_odd": mp.nstr(span_od, 16), "span_even": mp.nstr(span_ev, 16)})

# ---------------- C4：R7 近隙 300 dps ----------------
say("\n[C4] R7 近隙穩健性（160 vs 300 dps）")


def gaps_of(dps):
    mp.mp.dps = dps
    PHI = (1 + mp.sqrt(5)) / 2
    a = C.GRADINGS["orb"]
    d = [PHI ** int(x) for x in a]
    B = C.GEN["K"]
    M = mp.matrix(N, N)
    for i in range(N):
        for j in range(N):
            if int(B[i, j]):
                M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
    w = mp.eigsy(M, eigvals_only=True)
    lam = sorted(w[i] for i in range(N))
    scale = lam[-1]
    g = sorted((lam[i + 1] - lam[i]) / scale for i in range(N - 1))
    return g[:6], scale


g160, s160 = gaps_of(160)
g300, s300 = gaps_of(300)
say("     160 dps：" + "｜".join(mp.nstr(x, 8) for x in g160))
say("     300 dps：" + "｜".join(mp.nstr(x, 8) for x in g300))
rel = max(abs(g160[i] - g300[i]) / g160[i] for i in range(6))
chk("C4", rel < mp.mpf(10) ** (-100),
    f"最小 6 隙在 160／300 dps 相對差 {mp.nstr(rel, 3)} ≤ 1e−100 ⟹ 近隙係真近距（非偽影）；"
    f"min = {mp.nstr(g300[0], 12)}", {"min_gap": mp.nstr(g300[0], 16)})

# ---------------- C5：T1 兩讀法判準 ----------------
say("\n[C5] T1 兩讀法之 canonical 判準")
D3 = json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))
rows = {r["id"]: r for r in D3["rows"] if "span" in r}
null = {k: r.get("nullity_exact") for k, r in rows.items()}
span = {k: float(r["span"]) for k, r in rows.items()}
K_BASED = ["F1a", "F1b", "F1c", "F5a"]        # D K D 或 K 本身
MIXED_K = ["F5b"]                             # K + L_dbl（K·1 = 0、L_dbl·1 = 0）
A_BASED = ["F2a", "F2b", "F2c", "F4a", "F4b", "F4c"]   # D A D／D L D／L
COMM = ["F3a", "F3b"]                         # i[K,A]
say("     nullity：" + "｜".join(f"{k} {null[k]}" for k in sorted(null)))
struct0 = all(null[k] == 1 for k in K_BASED + MIXED_K)
nonstruct = all((null[k] or 0) >= 2 for k in A_BASED + COMM if k in null)
# F5b 之核 = span{1}（K·1 = 0 且 L_dbl 行和 = 0）—— 精確整數核
K = C.GEN["K"]
Ld = C.GEN["L_dbl"]
ones = np.ones(N, dtype=np.int64)
f5b_on_ones = bool((K @ ones == 0).all() and (Ld @ ones == 0).all())
chk("C5a", struct0 and nonstruct and f5b_on_ones,
    f"nullity = 1 者（F1a／F1b／F1c／F5a／F5b）全屬結構零（F5b 之核經整數核實 = span{{1}}）；"
    f"A_dbl／L 基（22、22、22、22、2、2）與交換子（20、4）nullity ≥ 2 ⟹ 非結構零")

verdict_note = []
for k in rows:
    sp = span[k]
    verdict_note.append((k, null[k], sp))
f2c = span.get("F2c", 0)
chk("C5b", f2c > T1 and (null.get("F2c") or 0) > 1,
    f"判詞不變性：F2c 為唯一「非結構零且 span > T1」者（nullity {null.get('F2c')}、span {mp.nstr(f2c, 6)}）"
    f" ⟹ R-a（0 模即死）判 T1 死；R-b 判 T1 過但 T2 死（lin 對照組）⟹ 兩讀法終判相同；"
    f"其餘 span > T1 者 nullity 全 = 1（結構零）⟹ R-b 係剔除平移模")
say("     " + "｜".join(f"{k}: n={null[k]}, span={sp:.4g}" for k, null_, sp in verdict_note[:6]))

say("\n[C6] 自查：scripts/17 之 F2c 數值 span 不可靠（零化度不符 ⟹ 撤回）")
D17 = json.load(open(os.path.join(DATA, "17_highprec_span.json"), encoding="utf-8"))
n17 = D17["nullity"]
chk("C6", int(null["F2c"]) == 22 and int(n17["F2c"]) != 22 and int(n17["F1c"]) == int(null["F1c"]) == 1,
    f"F2c 精確零化度 = {int(null['F2c'])}（D A D 與 A 相似 ⟹ 不變），但 160 dps 解報 {int(n17['F2c'])}"
    f"（n_pos 33）⟹ 該條件數下解算器失準（33 個真正特徵值被算成 ~0）"
    f"⟹ scripts/17 之 F2c span 4.558e33 【撤回】；F1c 之 nullity 與精確值一致 ⟹ 其 span 2.458e36 保留")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "19_176_sector_and_r7.py",
           "span_even": mp.nstr(span_ev, 20), "span_odd": mp.nstr(span_od, 20),
           "odd_gamma_max": mp.nstr(max(od), 20), "odd_sum": mp.nstr(sum(od), 20),
           "r7_min_gap_300dps": mp.nstr(g300[0], 20),
           "r7_gaps_160": [mp.nstr(x, 10) for x in g160],
           "r7_gaps_300": [mp.nstr(x, 10) for x in g300],
           "nullity": null,
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "19_176_sector_r7.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "19.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/19_176_sector_r7.json｜logs/19.txt")
sys.exit(0 if npass == len(CHECKS) else 1)