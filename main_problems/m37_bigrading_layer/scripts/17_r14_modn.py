#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/17 — R14：R5 判死 —— ℤ/n 值分次能否救 (2,36) ∧ (3,98)？
==================================================================================
判準（跑前寫死；docs/18 §二 R14.1–R14.5）：
  R14.1 ℤ/n 整數性：2t ≡ 3 (mod n) 何時可解 → 解得 t
  R14.2 同 n 下 36 需 kt ≡ 2：是否存在整數 k ≥ 1（36 之可造級 k ∈ {2..8}）
  R14.3 「deg = 2/3」之語義：ℤ/n 下只餘 mod-n 資訊 ⟹ 判準退化？
  R14.4 實例：ℤ/5、δ≡4 → 98(k=2) 落類 3、36(k=3) 落類 2；其整數度數為 8 與 12
  R14.5 判：ℤ/n 救唔到「度數」問題，只令判準退化
產物: data/17_r14_modn.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M37 scripts/17 — R14：ℤ/n 值分次 vs (2,36)/(3,98)")
print("=" * 78)

K36 = [2, 3, 4, 5, 6, 7, 8]      # 36 之可造 module 級（docs/08 objs36）

# ---------- R14.1／R14.2：逐 n 求 t ----------
rows = {}
for n in range(2, 13):
    sols_98 = [t for t in range(n) if (2 * t) % n == 3 % n]
    hits = []
    for t in sols_98:
        ks = [k for k in K36 if (k * t) % n == 2 % n]
        if ks:
            hits.append((t, ks))
    rows[n] = {"t_for_98": sols_98, "hits": hits}
lg("R14.1/2 逐 n 之解", {n: rows[n] for n in rows})

n_even_impossible = all(rows[n]["t_for_98"] == [] for n in (2, 4, 6, 8, 10, 12))
ck("R14.1 偶 n：2t ≡ 3 (mod n) 無解（2t 恆偶）⟹ ℤ/4 等全滅", n_even_impossible,
   f"n ∈ {{2,4,6,8,10,12}} 全部無解")

n5 = rows[5]
ck("R14.2 ℤ/5 有解：t = 4 ⟹ 98(k=2) 落類 3；36(k=3) 落類 2",
   n5["t_for_98"] == [4] and any(t == 4 and 3 in ks for t, ks in n5["hits"]),
   f"t_for_98 = {n5['t_for_98']}｜hits = {n5['hits']}")

# ---------- R14.4：整數度數 ----------
t5 = 4
int98, int36 = 2 * t5, 3 * t5
ck("R14.4 ℤ/5 之『到位』在整數度數下為 98@8、36@12 —— 皆非 3 或 2",
   (int98, int36) == (8, 12) and int98 != 3 and int36 != 2,
   f"2t = {int98}（≡3 mod 5）；3t = {int36}（≡2 mod 5）⟹ 只係 mod-5 巧合")

# ---------- R14.3：判準退化 ----------
ck("R14.3 ℤ/n 下『deg』只餘 mod-n 資訊：整數度數 8 與 3 在 ℤ/5 中不可分",
   (8 - 3) % 5 == 0,
   "⟹ 任何 deg ≡ 3 (mod 5) 之物件（含 deg 8、13、18…）皆『合格』⟹ 判準失去鑑別力")

ck("R14.5 判：ℤ/n 值分次救唔到度數問題；且令判準退化（故 M37 之值群必須係 ℤ 或 ℚ）",
   n_even_impossible and int98 == 8,
   "偶 n 無解；奇 n 有解但只係 mod-n 等式 ⟹ 語義已變")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/17 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "17_r14_modn.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "by_n": {str(n): rows[n] for n in rows},
               "verdict": {"R5": "ℤ/n 不值一救：偶 n 無解、奇 n 只係 mod-n 等式 ⟹ 判準退化",
                           "value_group": "必須 ℤ 或 ℚ"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)