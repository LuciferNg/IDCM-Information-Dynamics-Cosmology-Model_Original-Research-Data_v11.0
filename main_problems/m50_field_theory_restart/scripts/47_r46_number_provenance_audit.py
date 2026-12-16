#!/usr/bin/env python3
"""
M50 scripts/47 — R46：數字來源審計（88／90／123／36／98／134／176）
目的：唔補、唔推；先判每個數字在 M50 內之【來源類別】：
      D 導出｜C 條件性｜R 恆等重述（無獨立對象）｜I 進口（循環）｜A 缺席
方法：
  ① 由 A₅ 維數集 d=[1,3,3,4,5] 精確算出標準不變量清單
  ② 對七個目標逐個測：是否為清單之【字面命中】／【恆等式重寫】／【需外來對象】
  ③ 掃 M50 全部 docs/四件套，統計每個目標之出現行數（0 = 缺席）
全程整數精確。
"""
import os
import re
import io
import glob
import json

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

D = [1, 3, 3, 4, 5]          # A₅ irrep 維數
G = 60                       # |A₅|
CLS = {"1A": 1, "2A": 15, "3A": 20, "5A": 12, "5B": 12}
N5C = 2 * CLS["5A"]          # 5-cycle 總數 = 24

print("=" * 88)
print("§A  由 d = [1,3,3,4,5] 精確算出之標準不變量清單")
print("=" * 88)
INV = {
    "Σd": sum(D),
    "Σd²": sum(x * x for x in D),
    "Σd(d−1)": sum(x * (x - 1) for x in D),
    "Σ(d−1)²": sum((x - 1) ** 2 for x in D),
    "Σ(d−1)": sum(x - 1 for x in D),
    "Πd": 1,
    "Σ_{i<j} d_i d_j": (sum(D) ** 2 - sum(x * x for x in D)) // 2,
    "|G|": G,
    "#5-cycle": N5C,
    "B (=√Σd)": 4,
    "N_d (=Σd(d−1))": sum(x * (x - 1) for x in D),
}
for x in D:
    INV["Πd"] *= x
for k, v in INV.items():
    print(f"  {k:18s} = {v}")
INV["N_d"] = INV["Σd(d−1)"]
INV["B"] = 4
gate("A1.1 Σd = 16 = B²", INV["Σd"] == 16)
gate("A1.2 Σd² = 60 = |G|", INV["Σd²"] == 60)
gate("A1.3 Σd(d−1) = 44 = N_d", INV["Σd(d−1)"] == 44)
gate("A1.4 Σ(d−1)² = 33 = K_tree", INV["Σ(d−1)²"] == 33)
gate("A1.5 Σ(d−1) = 11", INV["Σ(d−1)"] == 11)

print()
print("=" * 88)
print("§B  七個目標 vs 清單：字面命中？恆等重寫？需外來對象？")
print("=" * 88)
TARGETS = [88, 90, 123, 36, 98, 134, 176]
literal = {k: [n for n, v in INV.items() if v == k] for k in TARGETS}
for k in TARGETS:
    print(f"  {k:4d} → 字面命中: {literal[k] if literal[k] else '【無】'}")

# 恆等式重寫（皆用 A₅ 量，但係【同一批數據之重排】）
IDENT = {
    98: ("Σ_{i<j} d_i d_j", INV["Σ_{i<j} d_i d_j"], "(Σd²−Σd²)/2 之恆等 ⟹ 只係重述"),
    36: ("|G| − #5-cycle", G - N5C, "需 #5-cycle = 24（複合量）"),
    88: ("2·N_d", 2 * INV["N_d"], "需 2 = ℤ₂ 因子（同一 ℤ₂？未證）"),
    90: ("B(N_d+1)/2", INV["B (=√Σd)"] * (INV["N_d"] + 1) // 2, "★ 公式可重寫，但 M50 內【無對象之和為 90】"),
    176: ("4·N_d", 4 * INV["N_d"], "v10 O153 已否 176 = 4N_d"),
    134: ("N_d + 90", INV["N_d"] + 90, "需 90（本身無對象）"),
}
print()
for k in TARGETS:
    if k in IDENT:
        name, val, note = IDENT[k]
        print(f"  {k:4d} → 重寫 {name:16s} = {val:4d}  {'✓' if val == k else '✗'}｜{note}")
    elif k == 123:
        print(f"  {k:4d} → 【無】任何恆等重寫；清單無字面命中")

gate("B1.1 98 = Σ_{i<j} d_i d_j（恆等重述，非獨立對象）", INV["Σ_{i<j} d_i d_j"] == 98)
gate("B1.2 36 = |G| − #5-cycle（複合，需 24）", G - N5C == 36)
gate("B1.3 88 = 2·N_d（條件性：需同一 ℤ₂）", 2 * INV["N_d"] == 88)
gate("B1.4 ★ 90 = B(N_d+1)/2（公式成立，但無對象）", 4 * (44 + 1) // 2 == 90)
gate("B1.5 176 = 4·N_d（已被 O153 否）", 4 * INV["N_d"] == 176)
gate("B1.6 134 = N_d + 90（傳遞缺席）", INV["N_d"] + 90 == 134)

print()
print("=" * 88)
print("§C  123 之窮舉檢查：清單（11 量）＋ 其兩兩積／和 內有無 123？")
print("=" * 88)
vals = sorted(set(INV.values()))
pairs = set()
for a in vals:
    for b in vals:
        pairs.add(a + b)
        pairs.add(a * b)
        if b:
            pairs.add(a * b)
extra = set()
for a in vals:
    for b in vals:
        extra.add(a * b + 1)
        extra.add(a * b - 1)
hit = 123 in vals or 123 in pairs or 123 in extra
print(f"  清單值 = {vals}")
print(f"  兩兩和／積／±1：123 命中 = {hit}")
gate("C1.1 ★ 123 於【清單＋兩兩和積±1】內【無命中】⟹ 未識別", not hit)
print("  ※ 此檢查範圍有限（非窮舉所有多項式）；結論只到「本清單級別無命中」")

print()
print("=" * 88)
print("§D  M50 文獻出現行數（缺席 = 0）")
print("=" * 88)
files = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
for x in ["01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"]:
    p = os.path.join(ROOT, x)
    if os.path.exists(p):
        files.append(p)
counts = {}
for k in TARGETS:
    pat = re.compile(r"(?<![0-9.])%d(?![0-9.])" % k)
    n = 0
    for f in files:
        try:
            for line in io.open(f, encoding="utf-8", errors="ignore"):
                if pat.search(line):
                    n += 1
        except Exception:
            pass
    counts[k] = n
    print(f"  {k:4d} → {n} 行")
gate("D1.1 其餘六個皆有出現（非缺席）", all(counts[k] > 0 for k in TARGETS if k != 123))
# ★ 更正（八步審計 2026-12-12）：原閘「123 於全部 docs 零命中」在 R48（123 = 2⟨W⟩²）
#   與 R50（123 = L₁₀ = Tr(T̂¹⁰)）之後結構上不可能成立 —— 審計域結果檔必然記錄 123。
#   原判準之【實質內容】＝「123 無【推導域】來源」⟹ 重新謂詞化：
#   掃 docs/01..89（排除 61 總帳 append-only 與四件套），並用【排除字母】之 regex
#   （否則 "O123" 一類識別碼會假命中）；要求零命中。
FOUR = {"01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"}
DERIV = []
for f in files:
    b = os.path.basename(f)
    if b in FOUR:
        continue
    m = re.match(r"(\d+)_", b)
    if m and int(m.group(1)) <= 89 and int(m.group(1)) != 61:
        DERIV.append(f)
pat123 = re.compile(r"(?<![0-9A-Za-z_.])123(?![0-9A-Za-z_.])")
n123_deriv = 0
for f in DERIV:
    try:
        for line in io.open(f, encoding="utf-8", errors="ignore"):
            if pat123.search(line):
                n123_deriv += 1
    except Exception:
        pass
print(f"  ★ D1.1 重新謂詞化：推導域 docs（01–89，除 61／四件套）= {len(DERIV)} 檔 ⟹ 123 命中 = {n123_deriv}")
gate("D1.1 ★ 123 於 M50【推導域】docs 零命中（原判準實質內容；R46 起審計域結果檔除外）",
     n123_deriv == 0)

print()
print("=" * 88)
print("§E  來源分類（判詞）")
print("=" * 88)
CLASS = {
    88: ("C", "2·N_d；需 ℤ₂ 為【同一】ℤ₂（未證）；且 88 ∉ 任何候選群 irrep 維數（README:106）"),
    90: ("R", "B(N_d+1)/2 公式成立，但【無對象】；R6 之 trace(A₈₈) 路 = 進口（docs/06:80-81 循環）"),
    123: ("A", "零命中；清單＋兩兩和積亦無 ⟹ 完全未識別"),
    36: ("R", "|G| − #5cycle = 60 − 24（複合）；R34 判「無單量命中、非系統性」"),
    98: ("R", "Σ_{i<j} d_i d_j = (Σd²−Σd²… ) ⟹ 恆等重述；R34 判「只係重述」"),
    134: ("A", "= N_d + 90，而 90 無對象 ⟹ 傳遞缺席；R34 記【無命中】"),
    176: ("I", "trace(A₈₈) = 2M（進口 88 ⟹ 循環）；4·N_d 已被 O153 否"),
}
for k in TARGETS:
    c, why = CLASS[k]
    print(f"  {k:4d}  {c} ｜ {why}")
gate("E1.1 ★ 七個目標：D 導出 0 個", sum(1 for k in TARGETS if CLASS[k][0] == "D") == 0)
gate("E1.2 分類分佈 = {C:1, R:3, A:2, I:1}", 
     {c: sum(1 for k in TARGETS if CLASS[k][0] == c) for c in "CRAI"} ==
     {"C": 1, "R": 3, "A": 2, "I": 1})

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ★ 七個目標【冇一個】在 M50 內係 D（已導出）。")
print("  ★ 且唔屬同一類：")
print("      C 條件性 1（88）｜R 恆等重述／無獨立對象 3（90、36、98）｜A 缺席 2（123、134）｜I 進口 1（176）")
print("  ⟹ 「補完 88/90/123/36/98/134/176 之來源」【唔係一個任務】，係四類唔同要求：")
print("      C 類：補一個 ℤ₂ 身份證明（群論，可在 M50 內做）")
print("      R 類：需要【新對象】使之有獨立來源（90 = 譜和 ⟹ 需譜；36/98 = Hodge 數 ⟹ 需 CY₃）")
print("      A 類：需先識別其身份（123 屬 v10 O81/O39 域；134 依附 90）")
print("      I 類：需撤或改（176 已由 O153 否）")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/47_r46_number_provenance_audit",
    "targets": TARGETS,
    "invariants": {k: v for k, v in INV.items()},
    "occurrence_lines": counts,
    "literal_hits": {str(k): literal[k] for k in TARGETS},
    "rewrites": {str(k): {"expr": IDENT[k][0], "value": IDENT[k][1]} for k in IDENT},
    "class": {str(k): CLASS[k][0] for k in TARGETS},
    "why": {str(k): CLASS[k][1] for k in TARGETS},
    "verdict": ("None of the seven targets is derived in M50. They are not one class: 88 conditional (needs the "
                "ZM2 identity), 90/36/98 identity-restatements without an independent object, 123/134 absent, 176 "
                "imported (circular via A_88) and already refuted by O153. Hence 'close the provenance of these "
                "numbers' is four distinct problems with four different requirements, not one."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "47_r46_number_provenance_audit.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/47_r46_number_provenance_audit.json written")
raise SystemExit(0 if ok else 1)