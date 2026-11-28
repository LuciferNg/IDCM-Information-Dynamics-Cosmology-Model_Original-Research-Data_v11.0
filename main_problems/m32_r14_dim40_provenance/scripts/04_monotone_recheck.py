#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""04 — 更正後之「維數 ⟹ distinct δ」律重檢（dim 用本 M 精確值；δ 用 M14 已量記錄）

★ 誠實標記：distinct δ 之數值【唔重算】（δ 定義屬 M14 corpus 算子，重算需其腳本），
  直接引用 M14 已落盤記錄，抄明出處與檔內鍵名：
    m45=20 / m90=22 / m88=28 / m180=42 → m14 `data/mrB_oos_dim3.json:421-426`（reference 塊）
    m60=18 / m176=44                   → m14 `data/mrB_oos_dim3.json:8 / :152`（n_distinct_delta）
  dim 用本 M `scripts/01` 之精確 ℚ-維數（`data/01_exact_dims.json`）—— 本輪唯一被更正之輸入。

判準（跑前寫死）：
  G1 以【corpus dim 欄】(45:6, 90:12, 180:24, 88:40) 作檢定 ⟹ 重現 corpus 之「單調律否證」
  G2 以【更正 dim 欄】(45:12, 90:12, 180:24, 88:20) 作檢定 ⟹ 四鏈不否證（dim 相同者 δ 可並列升）
  G3 六鏈（加 m60:8, m176:40）在更正 dim 下亦不否證 ⟹ 否證消失
  G4 同 dim 不同 δ（m45 δ20 vs m90 δ22，皆 dim 12）⟹ 維數非充分；單調序成立 ≠ 機制證成
  G5 corpus dim 欄兩處錯：45 記 6（真 12）、88 記 40（真 20）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DATA = os.path.join(HERE, "data")
DIMS = json.load(open(os.path.join(OUT_DATA, "01_exact_dims.json"), encoding="utf-8"))["chains"]

DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}          # 引用 M14（見檔頭）
CORPUS_DIM = {45: 6, 60: None, 88: 40, 90: 12, 176: None, 180: 24}  # corpus §二一／§二二 所寫

print("=" * 78)
print("M32/04 — 更正 dim 後之單調律重檢（δ 引用 M14，dim 為本 M 精確值）")
print("=" * 78)

res = {"gates": [], "table": {}}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


print("  m   ｜ corpus dim ｜ 更正 dim ｜ distinct δ")
for m in (45, 60, 88, 90, 176, 180):
    dm = DIMS[str(m)]["dim_exact"]
    res["table"][str(m)] = {"corpus_dim": CORPUS_DIM[m], "corrected_dim": dm, "distinct_delta": DELTA[m]}
    print(f"  {m:<4}｜ {str(CORPUS_DIM[m]):<10}｜ {dm:<8}｜ {DELTA[m]}")
print("-" * 78)


def check_monotone(pairs):
    """pairs = [(dim, delta)]：按 dim 排序後 δ 須非降；同 dim 內任何次序皆可。"""
    bad = []
    seq = sorted(set(d for d, _ in pairs))
    lo = {}
    for d, s in pairs:
        lo[d] = min(lo.get(d, s), s)
    prev = None
    for d in seq:
        if prev is not None and lo[d] < prev:
            bad.append(f"dim {d}: δ {lo[d]} < 較小 dim 段之 max δ {prev}")
        prev = lo[d]
    strict = all(lo[b] > lo[a] for a, b in zip(seq, seq[1:]))
    return bad, strict


def pairs_of(dims):
    return [(dims[m], DELTA[m]) for m in dims if dims[m] is not None]


four = (45, 90, 180, 88)
bad_c, _ = check_monotone(pairs_of(CORPUS_DIM))
gate("G1 corpus dim 欄 ⟹ 重現「單調律否證」", bool(bad_c), f"違例 {bad_c}")

bad_f, strict_f = check_monotone(
    [(DIMS[str(m)]["dim_exact"], DELTA[m]) for m in four])
gate("G2 更正 dim ⟹ 四鏈不否證", not bad_f, f"違例 {bad_f or '無'}；各 dim 段 δ 嚴格遞增={strict_f}")

six = (45, 60, 88, 90, 176, 180)
bad_s, strict_s = check_monotone([(DIMS[str(m)]["dim_exact"], DELTA[m]) for m in six])
gate("G3 更正 dim ⟹ 六鏈不否證", not bad_s, f"違例 {bad_s or '無'}；各 dim 段 δ 嚴格遞增={strict_s}")
print("       ⟹ corpus 之「反例 m88（40→28）」與「m60（8→18）」在更正 dim 下皆合律：")
print("          dim 8<12<20<24<40 對 δ 18<20/22<28<42<44 —— 單調而非反例")

tie = {}
for m in six:
    tie.setdefault(DIMS[str(m)]["dim_exact"], []).append((m, DELTA[m]))
collide = {d: v for d, v in tie.items() if len({s for _, s in v}) > 1}
gate("G4 同 dim 不同 δ（dim 12：m45 20／m90 22）", bool(collide), str(collide))
print("       ⟹ 維數係【必要之單調序】而非【充分控制量】：同維數下 δ 可差 2")

gate("G5 corpus dim 欄兩處錯（45 真 12；88 真 20）",
     DIMS["45"]["dim_exact"] == 12 and DIMS["88"]["dim_exact"] == 20,
     f"45:{DIMS['45']['dim_exact']} 88:{DIMS['88']['dim_exact']}")

print("-" * 78)
print("  對 corpus §二一 之判定：")
print("    ・cited 反例 m88（dim 40 → δ 28）：40 屬 176 鏈 ⟹ 反例【不存在】")
print("    ・另一處 dim 錯：m45 寫 6（真 12）⟹ corpus dim 欄整體不可用")
print("    ・用真 dim 重檢：六鏈【全部合單調】⟹「單調律否證」係 dim 欄錯誤所生之偽否證")
print("    ・但【不可】由此宣稱律已證成：6 點、同維數 δ 有差 ⟹ 僅「未否證」，非機制證明")
print("-" * 78)

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "04_monotone_recheck.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/04_monotone_recheck.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
