#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/27_ob12_representability.py — R10：OB12（D = 420 之獨立來源）可解性判定

§A 乘法族：S 之 ≤4 因子積，420 之表示；[400,440] 之覆蓋率（鑑別力）
§B 剔除 F₅ = 5（若判其屬結論衍生）⟹ 420 之表示數
§C 加法族：≤3 個 S-積之和，[400,440] 之覆蓋率（證明加法零鑑別力）
§D 判詞：可解性 no-go 之充分條件檢查

凍結於 docs/28（預註冊）。零新輸入、零隨機、精確整數。

輸出：data/run_27.log（尾行 PASS=*** FAIL=0）、data/27_ob12.json
"""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG, RES = [], {}
NP = NF = 0
PRD = {}


def prd(tag, hit, detail=""):
    """預測命中記錄（HIT／MISS）—— 與 chk 分流：預測唔中唔等於機器核對失敗。"""
    PRD[tag] = {"hit": bool(hit), "detail": detail}
    line = f"[{'HIT' if hit else 'MISS'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    return bool(hit)


def chk(tag, cond, detail=""):
    global NP, NF
    ok = bool(cond)
    NP += ok
    NF += (not ok)
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("")
    LOG.append(s)


# ══════════════════════════════════════════════════════════════
# ① S：結構常數集（docs/28 §2 凍結）
# ══════════════════════════════════════════════════════════════
S_FULL = {
    2: "μ²=γ_B",
    3: "N_gen",
    4: "B",
    5: "F₅（★雙重身份：A₅ 5 維 irrep）",
    7: "L₄=2B−1（內部模）",
    8: "2B",
    9: "2B+1（總模）",
    11: "L₅=R",
    16: "B²",
    22: "N_d/2",
    34: "dim K_tree",
    44: "N_d",
    88: "N（站）",
    90: "Σγ",
    123: "2⟨W⟩²",
    1496: "dim(K_chain⊗K_tree)",
}
TARGET = 420
LO, HI = 400, 440


def multiset_products(vals, kmax=4):
    """vals 之 ≤kmax 因子積（容許重複）→ {product: [tuple,…]}"""
    out = {}
    for k in range(1, kmax + 1):
        for c in itertools.combinations_with_replacement(sorted(vals), k):
            p = 1
            for x in c:
                p *= x
            out.setdefault(p, []).append(c)
    return out


def cov(prod_set, lo=LO, hi=HI):
    hit = [n for n in range(lo, hi + 1) if n in prod_set]
    return len(hit), (hi - lo + 1), sorted(set(range(lo, hi + 1)) - set(hit))


def main():
    # ── §A 乘法族（含 5）
    hdr("§A 乘法族：S 之 ≤4 因子積")
    P = multiset_products(S_FULL.keys(), 4)
    print(f"  族大小（相異積）= {len(P)}")
    reps = P.get(TARGET, [])
    print(f"  420 之表示（{len(reps)} 種）：{reps}")
    for c in reps:
        print("    ", " · ".join(f"{x}({S_FULL[x].split('（')[0]})" for x in c), "=", TARGET)
    chk("F1 事實：420 之乘法表示恰 1 種 = {3,4,5,7}",
        len(reps) == 1 and tuple(reps[0]) == (3, 4, 5, 7), f"{reps}")
    prd("P1 預測：420 之乘法表示恰 1 種 = {3,4,5,7}",
        len(reps) == 1 and tuple(reps[0]) == (3, 4, 5, 7), f"{reps}")

    n_hit, n_tot, miss = cov(P)
    frac = n_hit / n_tot
    print(f"  [{LO},{HI}] 覆蓋：{n_hit}/{n_tot} = {frac*100:.1f}%；未覆蓋 = {miss[:12]}")
    chk("F2 事實：[400,440] 乘法族覆蓋 = 6/41 = 14.6%", n_hit == 6 and n_tot == 41,
        f"{n_hit}/{n_tot} = {frac*100:.1f}%")
    prd("P2 預測：覆蓋率 ≥ 60%（預期「有表示」無鑑別力）", frac >= 0.60, f"實測 {frac*100:.1f}%")

    # ── §B 剔除 5
    hdr("§B 剔除 F₅ = 5（結論衍生之可能身份）")
    S_no5 = [k for k in S_FULL if k != 5]
    P5 = multiset_products(S_no5, 4)
    reps5 = P5.get(TARGET, [])
    print(f"  420 之表示（無 5）={reps5}")
    chk("F3 事實：剔除 5 ⟹ 420 之表示數 = 0", len(reps5) == 0, f"{len(reps5)} 種")
    prd("P3 預測：剔除 5 ⟹ 表示數 = 0", len(reps5) == 0, f"{len(reps5)} 種")
    # 為何：420 = 2²·3·5·7，S∖{5} 內唯一含因子 5 者為 90（2·3²·5），而 420/90 ∉ ℤ
    chk("F4 機制核：420 = 2²·3·5·7；S∖{5} 內含因子 5 者僅 90，420/90 非整數",
        (420 % 90) != 0 and all((x % 5) != 0 for x in S_no5 if x != 90),
        f"420/90 = {420/90:.6f}")

    # ── §C 加法族
    hdr("§C 加法族：≤3 個 S-積之和")
    base = set(S_FULL.keys()) | set(P.keys())
    base = {x for x in base if x <= HI}
    sums = set()
    for k in (1, 2, 3):
        for c in itertools.combinations_with_replacement(sorted(base), k):
            s = sum(c)
            if LO <= s <= HI:
                sums.add(s)
    n_hit2, n_tot2, miss2 = cov(sums)
    frac2 = n_hit2 / n_tot2
    print(f"  加法族 [{LO},{HI}] 覆蓋：{n_hit2}/{n_tot2} = {frac2*100:.1f}%；未覆蓋 = {miss2[:12]}")
    chk("F5 事實：加法族覆蓋 = 41/41 = 100%（加法零鑑別力）", n_hit2 == 41 and n_tot2 == 41,
        f"{n_hit2}/{n_tot2}")
    prd("P4 預測：加法族覆蓋率 ≥ 95%", frac2 >= 0.95, f"實測 {frac2*100:.1f}%")

    # 全區間對照（[1,1000]）
    n_hit3, n_tot3, _ = cov(set(P.keys()), 1, 1000)
    print(f"  （對照）乘法族 [1,1000] 覆蓋：{n_hit3}/{n_tot3} = {n_hit3/n_tot3*100:.1f}%")

    # ── §D 判詞
    hdr("§D 判詞（可解性）")
    cond = (frac >= 0.60) and (len(reps) == 1) and (len(reps5) == 0) and (frac2 >= 0.95)
    chk("F6 事實：no-go 充分條件不成立（覆蓋 14.6% < 60%）", cond is False,
        f"cov={frac*100:.1f}% rep={len(reps)} rep5={len(reps5)} add={frac2*100:.1f}%")
    prd("P5 預測：no-go 成立（P2 ∧ P1 ∧ P3 ∧ P4）", cond, "見 F6")
    verdict = [
        "D1 420 之唯一乘法表示 = 3·4·5·7 = N_gen·B·F₅·L₄ —— 但『5』之身份二義：鏈常數 F₅／A₅ 之 5 維 irrep。",
        "D2 該表示不對應任何已識別之扇區分解（3×4×5×7 需 4 個扇區之直積；本 O 無此結構）。",
        "D3 剔除 5 ⟹ 表示數 0（420 = 2²·3·5·7，S 內除 90 外無 5 因子，且 420/90 ∉ ℤ）。",
        "D4 ★P2 失敗：乘法族對 [400,440] 覆蓋僅 14.6%（6/41），遠低於預寫 60%。",
        "   ⟹ 方向與預期相反：『420 有唯一乘法表示』本身具選擇性，唔可以當 no-go 之佐證；",
        "     原預期（表示無鑑別力 ⟹ no-go）**不成立**。",
        "D5 加法族覆蓋 100%（41/41）⟹ 任何以加法湊出 420 之寫法零鑑別力，永久禁用作證據。",
        "D6 ⟹ OB12 判定：**no-go 未成立**（D1 充分條件失敗）。現狀 = 算術上唯一分解、結構上未識別：",
        "     判 arithmetic-only（🟡），禁作導出來源；除非上游識別出 3／4／5／7 四個扇區之直積。",
        "D7 重開條件（兩條，任一）：①上游給出深層扇區之結構定義（空間／算子），使 D 成為該空間維數；",
        "     ②識別出 N_gen ⊗ B ⊗ F₅ ⊗ L₄ 之四扇區直積（則 420 由結構導出，唯一觀測輸入消失）。",
    ]
    for v in verdict:
        print("  " + v)

    out = dict(S={str(k): v for k, v in S_FULL.items()}, target=TARGET,
               reps_420=[list(c) for c in reps], n_family=len(P),
               cov_400_440=[n_hit, n_tot], cov_400_440_missing=miss,
               reps_420_no5=[list(c) for c in reps5],
               cov_add_400_440=[n_hit2, n_tot2], cov_add_missing=miss2,
               cov_1_1000=[n_hit3, n_tot3], verdict=verdict, pred=PRD)
    (DATA / "27_ob12.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    hitn = sum(1 for v in PRD.values() if v["hit"])
    LOG.append("")
    LOG.append(f"PRED={hitn} HIT / {len(PRD)-hitn} MISS")
    LOG.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_27.log").write_text("\n".join(LOG) + "\n")
    print(f"\nPASS={NP} FAIL={NF}")
    return 1 if NF else 0


if __name__ == "__main__":
    raise SystemExit(main())
