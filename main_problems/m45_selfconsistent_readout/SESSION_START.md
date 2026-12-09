# SESSION_START — M45 自洽讀出層

**接手起點**。正典 = `01_problem_record.md`；本檔只給入口、必讀數、陷阱。

---

## §一 一句話

問：**有冇一個零自由係數嘅隱式方程 `F(m)=0`（只用格常數），喺 `[m_e, m_t]` 恰有 9 個實解，且 9 解比值 `dev ≤ 1%`？**

呢個係 M40 十一輪**唯一未封**嘅形態 —— M40 封咗「揀嘅」（顯式族＋指數），未封「解嘅」。

---

## §二 開工必讀三個數（勿重算）

```
需求下界           8.9773 bit（log₂504）
有界族天花板       X_min = 1547.3507（m_t/(M₀·4)，γ ≤ B = 4）
無界族成本         W(k) 32.265｜k³ 75.7｜球面 l 86.8 bit
```
M₀ = 0.0279009145112 GeV｜B = 4｜N_d = 44｜Σγ = 90（半環約定產物）

---

## §三 陷阱（六條，逐條都會咬人）

1. **「1 連續標度 ＋ 9 整數」必然擬合** —— M40 R12 實測：k³（無拓撲意義）0/9 失敗、maxdev 0.0696。
   ⟹ 每輪必附**同參數數對照族**；擬合改善唔算證據。
2. **解數 ≠ 9 即死或即計成本** —— 解數 >9 ⟹ 9·log₂N_sol bit；<9 ⟹ 不足。
3. **唔可以用擬合常數** —— F 只可用已註冊常數（γ_n、B、N_d、88、90、Σγ、M₀、ω_ring、M_Pl、R_world）。
4. **畫圖先於斷言** —— 先掃 `F(m)` 喺窗口嘅根數（分段單調 ⟹ 逐段 bisect），再談命中。
5. **判準先凍結**（`docs/01_prereg.md`）；首版錯保留 `XXa_`；dps ≥ 40（1e53 級 90）。
6. **跨 M 只經 register**；唔喺他 M 目錄寫檔；v11 前件唔引用 v10。

---

## §四 建議首步

```
1. 讀 M40 docs/18（值域—指數對偶）、docs/20（R11）、docs/22（R12 對照族）、docs/24（R13）
2. 讀 M26 final_result（特徵值型載體已封）—— 分清「特徵值」與「隱式方程」之差
3. 寫 docs/01_prereg.md：候選 F 清單 ＋ 解數判準 ＋ 命中判準 ＋ 對照族
4. 對每個 F：掃根數 → 若 ≠9 記錄並計成本；若 =9 做 H2
5. 全 F 死 ⟹ 收案（negative），判詞併入對偶
```

---

## §五 交付門檻

```
每 F 一支可重跑腳本（或一支腳本多 F，分節）｜data JSON｜logs append-only
final_result.md 用 RESULT_TEMPLATE（四態 emoji、無歷史敘事）
register：registered → partial → closed
```

---

## §六 狀態

```
register  v11.0/M45  state=registered  verdict=-  flags=opened-only; no-derivation
docs/ scripts/ data/  全空（本 session 只開不推）
```