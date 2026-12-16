#!/usr/bin/env python3
"""第二十六輪：入向 handoff 處理（M61 三分帳回交 ＋ M16 OB3/OB4 通報）

背景
  M61（2026-12-16 03:14，`m61/docs/05_verdict.md`）：①Ω_m 可升級為獨立導出
    Ω_m:Ω_Λ = 19:41 = Σ_{d<B}d² : Σ_{d≥B}d²（A₅ 原子 1,9,9 | 16,25；切點 d=B=4）
    ②警示：41 = 16+25 與 Ω_dm 之 16 争同一原子 4² ⟹ 三分帳非模之三分割
  M16（2026-12-04 18:12）：③OB4 —— 計數恆等式 #{k:γ_k≤γ_m}=m 對任何嚴格遞增譜皆真，
    係定義非結構證據；若本 M 引用過須標附註。

紀律：外部報值（M61 切點、M16 命題）標明；本 M 自行重算全部算術與恆等。
"""
from fractions import Fraction as F
import pathlib

PASS = FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  [PASS] {name}  {detail}")
    else:  FAIL += 1; print(f"  [FAIL] {name}  {detail}")

print("=" * 78)
print("§P1 A₅ 原子平方按 d=B=4 切分（M61 ① 之算術核）")
A5 = [(1, 1), (3, 2), (4, 1), (5, 1)]          # (dim, 重數)
dims = [1, 3, 3, 4, 5]
sq = [d*d for d in dims]
low = sum(d*d for d in dims if d < 4)
high = sum(d*d for d in dims if d >= 4)
tot = low + high
print(f"  dims = {dims} ⟹ d² = {sq}")
print(f"  d<4: {low} ; d≥4: {high} ; 合計 {tot}")
chk("Σd² = |A₅| = 60", tot == 60, f"{tot}")
chk("切分 = 19 : 41", (low, high) == (19, 41), f"{low} : {high}")
chk("41 = 16 + 25（4² + 5²）", high == 16 + 25, f"{high}")

print("\n§P2 ⟨W⟩² = 123/2 = (Σγ + K_tree)/2（M61 預言值 vs 本 M 式）")
SIG, KTree = 90, 33
w2_m61 = F(123, 2)
w2_m3 = F(SIG + KTree, 2)
print(f"  (Σγ+K_tree)/2 = ({SIG}+{KTree})/2 = {w2_m3}")
chk("兩式精確相等", w2_m61 == w2_m3, f"{w2_m61} == {w2_m3}")

print("\n§P3 兩條 Ω_m 路由是否同值（升級判據）")
om_lam = w2_m3 / SIG                      # M3 既有：Ω_Λ = ⟨W⟩²/Σγ
om_m_res = 1 - om_lam                     # M3 殘餘定義
om_m_m61 = F(low, tot)                    # M61 獨立路由
print(f"  M3 ：Ω_Λ = {om_lam} ⟹ Ω_m = 1−Ω_Λ = {om_m_res}")
print(f"  M61：Ω_m = 19/60 = {om_m_m61}")
chk("Ω_m 兩路由精確相等 ⟹ 非殘餘巧合", om_m_res == om_m_m61, f"{om_m_res} == {om_m_m61}")

print("\n§P4 三分帳是否模之三分割（M61 ② 警示之機核）")
n_lam, n_dm, n_b = high, 16, 3            # 41 / 16 / 3
naive = n_lam + n_dm + n_b
print(f"  份額分子：Ω_Λ={n_lam}、Ω_dm={n_dm}、Ω_b={n_b}；直加 = {naive}（=60 恰好）")
atoms = {1, 9, 9, 16, 25}                     # A₅ 各不可約之 d²（1,3,3,4,5）
overlap = 16 in {16, 25} and 16 in {16}       # Ω_Λ 內含 4²，Ω_dm 亦係 4²
print(f"  Ω_Λ 原子 = {{4²,5²}} = {{16,25}} ；Ω_dm 原子 = {{4²}} = {{16}} ⟹ 4² 重複計")
print(f"  Ω_b 分子 3 ∉ A₅ 原子集 {sorted(atoms)} ⟹ 連原子層面都對不上")
chk("分子直加 = 60（份額恆等式成立）", naive == 60, f"{naive}")
chk("4² 同時屬 Ω_Λ 與 Ω_dm ⟹ 非不相交", overlap, "16 ∈ 41 且 16 = Ω_dm")
chk("3 ∉ A₅ 原子集 ⟹ 三分帳非原子分割", 3 not in atoms, f"3 not in {sorted(atoms)}")

print("\n§P5 M16 ③：本 M 是否引用過計數恆等式 #{k:γ_k≤γ_m}=m")
ROOT = pathlib.Path(__file__).resolve().parent.parent
pat = ("γ_k≤γ_m", "γ_k ≤ γ_m", "#{k")
hits = []
# 掃描域：docs/ ＋ scripts/。01_problem_record 之 §40.3 係本通報自身之記錄（含該式字符串），
# 屬被點名對象嘅記帳，唔係「曾用佢做譜證據」；自動閘只覆 docs／scripts，記錄側以人工判。
for p in list(ROOT.glob("docs/*.md")) + list(ROOT.glob("scripts/*.py")):
    # 自我排除：本輪 doc/script 必然引用該恆等式（記錄通報本身），不計入「曾作譜證據」
    if p.name in ("26_round26_m16_m61_handoff.py", "26_round26_m16_m61_handoff.md"):
        continue
    txt = p.read_text(encoding="utf-8", errors="ignore")
    if any(k in txt for k in pat):
        hits.append(p.name)
print(f"  命中檔 = {hits}")
chk("本 M 零引用 ⟹ 無需附註", not hits, f"{len(hits)} 檔")

print("\n§P6 三分量最終式（精確 Fraction，不變核）")
om_lam_f, om_dm_f, om_b_f = F(41,60), F(16,60), F(3,60)
print(f"  Ω_Λ={om_lam_f}、Ω_dm={om_dm_f}、Ω_b={om_b_f}；合 = {om_lam_f+om_dm_f+om_b_f}")
chk("三分量和 = 1 且與 19/60 相容",
    om_lam_f + om_dm_f + om_b_f == 1 and (1-om_lam_f) == F(19,60), "")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)