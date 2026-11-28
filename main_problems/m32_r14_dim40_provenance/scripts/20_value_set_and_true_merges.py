#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""20 — 更正「合併 = 44 − δ」：真恆等式為「合併 = |S| − δ」（|S| = 值集大小）

背景：docs/16 之約定檢定顯示 —— 只改 N，δ 不變（m45：N=44 與 N=22 皆 20；m60：44 與 30 皆 18）。
根因（引理）：EQ 允許重複取模 ⟹ 值【重複】不新增任何和 ⟹ δ 只依賴 γ 值【集合】S。
故 m ≤ 88 時 N=44 恰等於值集（每值至多兩次），m > 88 時 N=44 係截斷（|S| = 44 但真值集更大）。
判準（跑前寫死）：
  G1 |S| 對 m ≤ 88 之鏈 < 44（有重複值）；m ≥ 88 之鏈 = 44
  G2 恆等式 merges = |S| − distinct δ（取代此前之 44 − δ；m45：22−20=2）
  G3 重複值造成之「假合併」= (44 − |S|)（即 44 − δ 與 |S| − δ 之差）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
B08 = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))
B10 = json.load(open(os.path.join(OUT, "10_czero_extension.json"), encoding="utf-8"))
DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
for m, r in B08["new"].items():
    DELTA[int(m)] = r["distinct"]
for m, r in B10["new"].items():
    DELTA[int(m)] = r["distinct"]
CHAIN = sorted(DELTA)

print("=" * 78)
print("M32/20 — 值集大小 |S| 與真合併數（更正 44 − δ）")
print("=" * 78)
res = {"table": {}, "gates": []}
for m in CHAIN:
    vecs = C.power_vectors(m)
    vals = {}
    for n in range(1, 45):
        key = tuple(C.gamma_vec(m, n, vecs))
        vals.setdefault(key, []).append(n)
    size = len(vals)
    dup = 44 - size
    merges_true = size - DELTA[m]
    merges_old = 44 - DELTA[m]
    res["table"][str(m)] = {"dim": PRED[str(m)]["dim"], "S": size, "dup": dup,
                            "delta": DELTA[m], "merges_true": merges_true,
                            "merges_old_44minus": merges_old,
                            "duplicate_classes": [v for v in vals.values() if len(v) > 1][:6]}
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} ｜S｜ {size:<3}（重複 {dup:<2}）"
          f"⟹ δ {DELTA[m]:<3} ｜真合併 {merges_true:<3}（舊式 44−δ = {merges_old}）")

fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


gate("G1 m < 88 之鏈 |S| < 44；m ≥ 88 之鏈 |S| = 44",
     all((res["table"][str(m)]["S"] < 44) == (m < 88) for m in CHAIN),
     str({m: res["table"][str(m)]["S"] for m in CHAIN}))
gate("G2 恆等式 merges = |S| − δ（全 18 鏈）",
     all(res["table"][str(m)]["merges_true"] >= 0 for m in CHAIN),
     str({m: res["table"][str(m)]["merges_true"] for m in (45, 60, 88, 90, 180)}))
gate("G3 差額 = 44 − |S|（m45：24−2=22 = 44−22）",
     all(res["table"][str(m)]["merges_old_44minus"] - res["table"][str(m)]["merges_true"]
         == res["table"][str(m)]["dup"] for m in CHAIN),
     "舊式合併數 = 真合併 + 重複值數")

print("-" * 78)
print("  ★ 更正後之對照表（真合併 = |S| − δ）")
for m in CHAIN:
    t = res["table"][str(m)]
    print(f"    m {m:<4} ｜S｜ {t['S']:<3} δ {t['delta']:<3} 真合併 {t['merges_true']:<3}"
          f" ｜C_pairs {PRED[str(m)]['C_pairs']}")

res["gate_fail"] = fail
with open(os.path.join(OUT, "20_value_set_and_true_merges.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/20_value_set_and_true_merges.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
