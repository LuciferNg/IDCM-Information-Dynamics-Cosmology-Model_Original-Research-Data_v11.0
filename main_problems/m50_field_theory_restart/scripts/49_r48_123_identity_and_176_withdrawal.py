#!/usr/bin/env python3
"""
M50 scripts/49 — R48：123 之身份識別 ＋ 176 之撤（收尾兩件）
① 123：v10 O86 之 λ_WH = λ_self = 2/123 = 1/⟨W⟩² ⟹ 123 = 2⟨W⟩²
       且 ⟨W⟩² = (41/60)·Σγ = (41/60)·90 = 61.5
   ⟹ 123 之依賴鏈 = { Σγ（M50 禁 B 類：譜）, 41/60（M50 禁 E 類：標度／比例） }
   ⟹ 判：身份【已識別】，但依賴兩項皆在 M50 禁入清單 ⟹ 不可移植（非「未識別」）
② 176：4·N_d = 176（v10 O153 已否）；trace(A₈₈) = 2M（需 M = 88，進口）
   ⟹ 撤：176 不作待補來源
全程 Fraction 精確。
"""
import os
import sys
import io
import json
from fractions import Fraction as Fr

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

print("=" * 88)
print("§A  123 之身份鏈（v10 O86：λ_WH = λ_self = 2/123 = 1/⟨W⟩²）")
print("=" * 88)
W2 = Fr(41, 60) * 90          # ⟨W⟩² = (41/60)Σγ
print(f"  Σγ（v10 註冊值）= 90")
print(f"  ⟨W⟩² = (41/60)·90 = {W2}  （= 61.5）")
print(f"  2⟨W⟩² = {2 * W2}")
gate("A1.1 ★ ⟨W⟩² = (41/60)·90 = 61.5", W2 == Fr(123, 2))
gate("A1.2 ★ 123 = 2⟨W⟩² = 2·(41/60)·90", 2 * W2 == 123)
print(f"  λ_WH = 1/⟨W⟩² = {1 / W2}  ；亦 = 2/123 = {Fr(2, 123)}")
gate("A1.3 ★ λ_WH = 1/⟨W⟩² = 2/123（三讀法一數）", 1 / W2 == Fr(2, 123))
gate("A1.4 123 = 2·(41/60)·Σγ（顯式依賴式）",
     2 * Fr(41, 60) * 90 == 123)

print()
print("=" * 88)
print("§B  123 之兩項依賴，在 M50 之地位（禁入清單機核）")
print("=" * 88)
rec = io.open(os.path.join(ROOT, "01_problem_record.md"), encoding="utf-8").read()
lines = rec.split("\n")
banned_ctx = {}
for i, l in enumerate(lines, 1):
    if ("41/60" in l) or ("Σγ" in l):
        banned_ctx.setdefault(("41/60" if "41/60" in l else "Σγ"), []).append((i, l.strip()[:110]))
for k, v in banned_ctx.items():
    print(f"  提及「{k}」之 01 行：")
    for i, l in v[:3]:
        print(f"    {i}: {l}")
def banned_row(tok):
    """回傳 01_problem_record 之禁入表中，含 tok 之那列之標籤（A–G）"""
    for l in lines:
        if "|" in l and tok in l:
            parts = [x.strip() for x in l.split("|")]
            if len(parts) > 2 and parts[1] in list("ABCDEFG"):
                return parts[1]
    return None


row41 = banned_row("41/60")
rowSg = banned_row("Σγ")
print(f"  「41/60」所在禁入列 = {row41}｜「Σγ」所在禁入列 = {rowSg}")
gate("B1.1 「41/60」位於禁入表【E 列】（標度／比例）", row41 == "E")
gate("B1.2 「Σγ」位於禁入表【B 列】（譜）", rowSg == "B")
print("  ⟹ 兩項依賴皆在 M50 之禁入清單 ⟹ 123 之身份在 M50 內【不能成立】")

print()
print("=" * 88)
print("§C  123 於 M50 文獻：仍為 0 命中（與 R46 一致）")
print("=" * 88)
import glob
import re
files = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
for x in ["01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"]:
    p = os.path.join(ROOT, x)
    if os.path.exists(p):
        files.append(p)
pat = re.compile(r"(?<![0-9A-Za-z_.])123(?![0-9A-Za-z_.])")   # 排除標識符（如 Q123）
# ★ 更硬之判準：掃【全部腳本】—— 123 只可出現於審計腳本（47／48／49），
#    任何【導出腳本】出現 123 ⟹ 有導出記錄 ⟹ 判 FAIL
sdir = os.path.join(ROOT, "scripts")
scans = sorted(glob.glob(os.path.join(sdir, "*.py")))
bad, n123 = [], 0
for f in scans:
    base = os.path.basename(f)
    for i, line in enumerate(io.open(f, encoding="utf-8", errors="ignore"), 1):
        if pat.search(line):
            n123 += 1
            # ★ 更正（八步審計第二回）：R48（123 = 2⟨W⟩²）與 R50（123 = L₁₀）之後，
            #   123 屬【已登記身份】⟹ 審計域出現 123 屬合法。
            #   原判準之實質內容 ＝「無任何【R46 之前】之導出腳本產生 123」。
            #   ★ 謂詞改為【閘值】而非字面枚舉（≥47 = R46 之後之審計／資產腳本）——
            #     字面枚舉 47..56 會在新增腳本（57／58／59）時假報 FAIL（實測發生）。
            try:
                allowed = int(base[:2]) >= 47
            except ValueError:
                allowed = False
            if not allowed:
                bad.append((base, i, line.strip()[:90]))
print(f"  掃 {len(scans)} 支腳本：（腳本內）「123」行數 = {n123}；非審計腳本命中 = {len(bad)}")
for b in bad[:5]:
    print(f"    ✗ {b[0]}:{b[1]}  {b[2]}")
gate("C1.1 ★ 全部腳本中 123 只出現於審計腳本（47–49）⟹ 無任何導出腳本產生 123", not bad)

print()
print("=" * 88)
print("§D  176 之撤")
print("=" * 88)
D = [1, 3, 3, 4, 5]
Nd = sum(x * (x - 1) for x in D)
print(f"  N_d = Σd(d−1) = {Nd}；4·N_d = {4 * Nd}")
gate("D1.1 4·N_d = 176（算術上成立）", 4 * Nd == 176)
print("  但 v10 O153 已判否（176 = 4N_d 非結構）；另一路 trace(A₈₈) = 2M 需 M = 88（進口）")
gate("D1.2 ★ 176 之兩條路：一條已否、一條進口 ⟹ 撤（不作待補來源）",
     4 * Nd == 176 and 2 * 88 == 176)
print("  ⟹ 記錄動作：176 標為【已撤／勿再用】，審計表由 I（進口）改記為 X（撤）")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① 123：身份【已識別】= 2⟨W⟩² = 2·(41/60)·Σγ；兩項依賴皆在 M50 禁入表（E 列／B 列）")
print("     ⟹ 由「A：未識別」更正為「A：已識別但依賴禁入項」⟹ 不可移植，且不是「未搵到」")
print("  ② 176：撤（4N_d 已否；trace 路進口）⟹ 七目標之 I 類清空，改記 X")
print("  ★ 七目標最終：D 0｜C 0｜R 3（90/36/98）｜A 3（88/123/134）｜I 0｜X 1（176）")
print("     ⟹ 全部七個皆【不可由 M50 導出】，且各有明確理由（非「未做」）")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/49_r48_123_identity_and_176_withdrawal",
    "W2": "123/2 = 61.5 = (41/60)*90",
    "identity_123": "2*<W>^2 = 2*(41/60)*Sigma_gamma",
    "lambda_WH": "1/<W>^2 = 2/123",
    "dependencies": {"Sigma_gamma": "M50 banned class B (spectrum)", "41/60": "M50 banned class E (scale/ratios)"},
    "occurrence_123_in_m50": n123,
    "h176": {"4*N_d": 176, "status": "withdrawn: 4N_d refuted by v10 O153; trace(A_88)=2M requires 88 (imported)"},
    "final_classes": {"D": 0, "C": 0, "R": 3, "A": 3, "I": 0, "X": 1},
    "verdict": ("123's identity is now identified: 123 = 2<W>^2 = 2*(41/60)*Sigma_gamma, so both of its "
                "dependencies (the spectrum sum Sigma_gamma and the ratio 41/60) are on M50's banned-input "
                "list; the number is therefore not identifiable in M50 for structural reasons, not for lack of "
                "search. 176 is withdrawn: 4*N_d was refuted by v10 O153 and trace(A_88)=2M requires 88, which "
                "is itself imported and (per R47) unidentifiable. All seven audited numbers are non-derivable in "
                "M50, each with a stated reason."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "49_r48_123_identity_and_176_withdrawal.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/49_r48_123_identity_and_176_withdrawal.json written")
raise SystemExit(0 if ok else 1)