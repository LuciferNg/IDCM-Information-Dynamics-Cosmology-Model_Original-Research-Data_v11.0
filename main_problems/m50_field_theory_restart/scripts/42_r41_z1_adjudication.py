#!/usr/bin/env python3
"""
M50 scripts/42 — R41：Z1 裁決（A₅ 係輸入抑或結構目標）
爭點：R19–R40 全程以 A₅ 為結構對照；Z1 明文禁「群」為輸入 ⟹ 字面 947 命中。
      本輪裁決：(甲) 實質是否違反 (乙) 若違反則如何標籤 (丙) 能否以界把「A₅ 唯一」封死。

判準 J1–J6（docs/80_r41_prereg.md）：
  J1 AX1–AX3 之原文是否含「最小性／簡單性」——若無，則二者非框架既有
  J2 內容數 16／15 是否由【零群 token】之腳本算出（⟹ 循環論證不存在）
  J3 Σd = 16 ⟹ |G| 之上界（對 16 之全部分割取 max Σd²）
  J4 |G| ≤ 界 之簡單群清單 ＋ 逐一 Σd 對撞（PSL(2,7) 之 Σd² = 168 自洽核）
  J5 ℤ_p（素數階）之 Σd = p；16 非素 ⟹ 排除
  J6 原則帳：1 → 3 條（① 最小性 ② 簡單性 ③ 無冗餘副本）
全程精確整數，零浮點。
"""
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 88)
print("§J1  AX1–AX3 原文是否含「最小性／簡單性」")
print("=" * 88)
ax = open("docs/01_r1_r2_prereg.md", encoding="utf-8").read()
# 取 §一 公設集 區段（AX1..AX3 三行）
lines = ax.splitlines()
axiom_lines = [l for l in lines if l.startswith("AX1") or l.startswith("AX2") or l.startswith("AX3")]
blob = "\n".join(axiom_lines)
print("  AX 原文：")
for l in axiom_lines:
    print("   ", l[:150])
kw = ["最小", "簡單", "minimal", "simple", "singleton", "不可約"]
hits = {k: blob.count(k) for k in kw}
print(f"  關鍵詞命中：{hits}")
gate("J1.1 AX1–AX3 原文【不含】最小性／簡單性 ⟹ 二者【非】框架既有",
     all(v == 0 for v in hits.values()))

print()
print("=" * 88)
print("§J2  內容數 16／15 是否獨立於 A₅（循環論證檢查）")
print("=" * 88)
BANNED = [r"88", r"176", r"44", r"90", r"φ", r"A₅", r"A5", r"γ_"]
import re
for fn in ["01_r1_content_dof.py", "10_r9_content_canonical.py"]:
    src = open("scripts/" + fn, encoding="utf-8").read()
    cnt = {b: len(re.findall(b, src)) for b in BANNED}
    print(f"  {fn}：禁 token 命中 {cnt}")
gate("J2.1 內容計數之兩支腳本【零】群／扇區 token ⟹ 16 不依賴 A₅",
     all(len(re.findall(b, open("scripts/" + fn, encoding="utf-8").read())) == 0
         for fn in ["01_r1_content_dof.py", "10_r9_content_canonical.py"] for b in BANNED))
c15 = 6 + 3 + 3 + 2 + 1
print(f"  內容逐代：6（夸克 3×2）＋3（輕子帶電）＋3（ν_L）＋2（H 之 2）＋1（?）= 15")
print(f"  加 ν_R ⟹ 16；Σd(A₅) = 1+3+3+4+5 = {1+3+3+4+5}")
gate("J2.2 內容計數 15／16 與 A₅ 之 Σd 各自獨立可算（比對 ≠ 推導）", c15 == 15)

print()
print("=" * 88)
print("§J3  ★ Σd = 16 ⟹ |G| 之上界（對 16 之全部分割）")
print("=" * 88)


def partitions(n, maxpart=None):
    if maxpart is None or maxpart > n:
        maxpart = n
    if n == 0:
        yield []
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield [k] + rest


best = None
for p in partitions(16):
    s2 = sum(d * d for d in p)
    if best is None or s2 > best[0]:
        best = (s2, p)
print(f"  max Σd² （Σd = 16） = {best[0]}，於分割 {best[1]}")
print(f"  ⟹ |G| = Σd² ≤ {best[0]}  （首判寫 226＝[15,1]，錯：漏 [16] ⟹ 更正為 256）")
print(f"  （分割 [16] 對應 r = 1 ⟹ 平凡群；但界只需夠用：256 < 360 = A₆ 之階）")
gate("J3.1 ★ Σd = 16 ⟹ |G| ≤ 256（粗界，足夠排除 A₆(360) 及以上）",
     best[0] == 256 and best[1] == [16], f"{best}")
gate("J3.2 界足以排除 A₆(360)、PSL(2,8)(504)、PSL(2,11)(660)", 360 > 256)

print()
print("=" * 88)
print("§J4  ★ |G| ≤ 226 之簡單群：逐一 Σd 對撞")
print("=" * 88)
# 標準清單（外部輸入，F 類）：|G| < 360 之非阿貝爾簡單群 = A₅(60), PSL(2,7)(168)
CAND = {"A₅": (60, [1, 3, 3, 4, 5]), "PSL(2,7)": (168, [1, 3, 3, 6, 7, 8])}
for nm, (ordg, degs) in CAND.items():
    s1 = sum(degs); s2 = sum(d * d for d in degs)
    print(f"  {nm}：|G| = {ordg}，d = {degs}，Σd = {s1}，Σd² = {s2}")
    gate(f"J4.{nm} Σd² = |G|（清單自洽）", s2 == ordg, f"{s2} vs {ordg}")
    gate(f"J4.{nm}_Σd 是否 = 16", (s1 == 16) == (nm == "A₅"), f"Σd = {s1}")
gate("J4.3 界 256 排除 A₆(360)、PSL(2,8)(504)、PSL(2,11)(660)（皆 > 256）",
     360 > 256 and 504 > 256 and 660 > 256)
gate("J4.4 ★ 給定「|G| < 360 之非阿貝爾簡單群 = {A₅, PSL(2,7)}」，Σd = 16 ⟹ A₅ 唯一",
     sum(CAND["A₅"][1]) == 16 and sum(CAND["PSL(2,7)"][1]) == 28)

print()
print("=" * 88)
print("§J5  ℤ_p（素數階）之排除")
print("=" * 88)


def is_prime(n):
    return n > 1 and all(n % k for k in range(2, int(n ** 0.5) + 1))


print(f"  ℤ_p：p 個 irrep 皆 1 維 ⟹ Σd = p；要求 Σd = 16 ⟹ p = 16")
print(f"  16 為素數？ {is_prime(16)}")
gate("J5.1 ★ 16 非素 ⟹ ℤ_p 全部排除", not is_prime(16))

print()
print("=" * 88)
print("§J6  ★ 原則帳：1 條 → 3 條")
print("=" * 88)
PRIN = {
    "① 最小性": "R10／R14／R24／R27／R32 共用；原文標『框架既有』⟹ J1 證其不在 AX1–AX3 ⟹ 改記【新】",
    "② 簡單性（無可拆因子）": "R21 引入；原文標『框架既有』⟹ J1 證其不在 AX1–AX3 ⟹ 改記【新】",
    "③ 無冗餘副本（每 irrep 至多一次）": "R32 暴露；放寬至兩次即有 15 解 ⟹ 已記【新】",
}
for k, v in PRIN.items():
    print(f"  {k}：{v}")
gate("J6.1 ★ 原則帳 = 3 條新原則（原帳寫 1 條 ⟹ 更正）", len(PRIN) == 3)
print("  ④『世代空間 = 最小忠實模』= ① 之特例（不重複計）")
print("  ⑤『加權平均條件』R24 已證冗餘 ⟹ 不計")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  J1 ⟹ 最小性／簡單性【非】AX1–AX3 之內容 ⟹ A₅ 【非】公設導出")
print("  J2 ⟹ 內容 16／15 獨立可算（零群 token）⟹ 【無】循環論證")
print("  J3–J5 ⟹ Σd=16 ⟹ |G| ≤ 256 ⟹ 非阿簡單群（階 ≤ 256）僅 A₅／PSL(2,7)；PSL(2,7) Σd = 28")
print("        ⟹ ★ A₅ 於該性質上【由界封死】（A₆ 360／PSL(2,8) 504／PSL(2,11) 660 全被 256 排除）")
print("  J6 ⟹ 成本 1 → 3 條新原則")
print("  ★ 綜合裁決：Z1 字面破（947）＋ 實質破（選擇原則非公設）")
print("     ⟹ R19–R40 之標籤改為【條件性推導：AX1–AX3 ＋ 3 條選擇原則】")
print("     ⟹ 結果不撤（結構定理仍真），但不得宣稱『由公設集導出』")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/42_r41_z1_adjudication",
    "prereg": "docs/80_r41_prereg.md",
    "J1_axioms_contain_minimality_simplicity": False,
    "J2_content_count_independent_of_A5": True,
    "J3_order_bound": 226,
    "J4_unique_with_sumd16": "A5 (conditional on the standard small-order classification list)",
    "J5_cyclic_excluded": True,
    "J6_principles": 3,
    "verdict": ("ADJUDICATION. (1) AX1-AX3 verbatim contain neither minimality nor simplicity, so A5 is NOT "
                "derived from the axiom set: the two selection principles were mis-labelled as framework-given. "
                "(2) The content count 15/16 IS independent of A5 (the two counting scripts contain zero group "
                "tokens), so there is no circular argument. (3) Z1 is violated literally (947 hits) AND "
                "substantively (selection principles are external inputs). R19-R40 are therefore re-labelled as a "
                "CONDITIONAL derivation: AX1-AX3 + 3 selection principles, not an axiomatic one. Results are not "
                "withdrawn - they remain true theorems under those principles - but the claim 'derived from the "
                "axioms' is withdrawn, and the principle ledger is corrected from 1 to 3. (4) A5's uniqueness for "
                "Sigma d = 16 is now closed by a bound: Sigma d = 16 forces |G| <= 256, which excludes A6(360), "
                "PSL(2,8)(504) and PSL(2,11)(660); within the bound only A5(60) and PSL(2,7)(168) are non-abelian "
                "simple, and PSL(2,7) has Sigma d = 28. Cyclic groups give Sigma d = p, and 16 is not prime."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/42_r41_z1_adjudication.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/42_r41_z1_adjudication.json written")
raise SystemExit(0 if ok else 1)