# M65 — W-field ↔ A₅ flavon 接口

**狀態**：🟡 partial（二十一輪｜**167/167 gates PASS**｜審計 129/129）｜立題 2026-12-24｜首推 2026-12-27（R4 自更正）

```text
T2 🟡 條件性（λ_mix = 0 僅在純模數界面 B = d = 0；R4 更正）｜T1 🟡 q_φ = 1（≡1 mod 2）｜T3 🟡 內容（min = log₂5 = 2.32 bit）
```

## 一句話

```text
W-field（88-site 環側、U(1)_W）與 A₅ flavon（V₅、形狀側）之接口三問：
① flavon 之 U(1)_W 荷   ② |φ|²|W|² 之係數 λ_mix   ③ 為何恰係此二扇區
```

## 缺口出處（原句級）

```text
M57 docs/45_r25_wfield_six_questions.md §四 Q1–Q3
M57 scripts/25（5/5 PASS）：|Aut(C_88)| = 176 = 2N_d、3∤、5∤ ⟹ Hom(A₅, Aut) = 1 ⟹ A₅ ↛ 環
                          ⟹ V₅ 非環模 span ⟹ 兩扇區之外部積（「W 分化出 flavon」= no-go）
不由 M57／M28 承接之理由：兩 session 各自封邊（M57 禁新扇區；M28 只用環側）
```

## 結構

```text
01_problem_record.md   §一 問題｜§二 出處｜§三 已知（不可重做）｜§四 三問
                       §五 K｜§六 Z｜§七 格式｜§八 依賴｜§九 成本｜§十 輪次（2026-12-27）
SESSION_START.md       開跑第一步與硬界線（＋開工記錄）
docs/01–06           prereg／result ×3（R1 荷｜R2 λ_mix｜R3 扇區數）
scripts/m65lib.py      共用庫（A₅=icosahedral rotation group、Fraction 精確 V₅）
scripts/00–03          01 15/15｜02 14/14｜03 8/8｜00_audit_verify 21/21
data/ logs/            同名對齊（data ≡ scripts/<stem>.json）
final_result.md        判詞表／公式／殘留 R-a…R-e
```

## 依賴（只讀）

```text
v10：O37｜O39（μ²=2, λ=2/123, ⟨W⟩²=61.5, V''=8）｜O204（W = K_chain⊗K_tree 之實現, 456/456）
v11：M4（味屬 K_chain）｜M28（g₄=16/41）｜M50（軸型表、ZY1/R69/R70）｜M52｜M57（R23/R25）｜M64（closed）
```