# SESSION_START — M44 樹側離散索引層

**接手起點**。讀完本檔即可開推；`01_problem_record.md` 係正典，本檔只給入口與陷阱。

---

## §一 你要做嘅事（一句）

判 **`K_tree` 之分支拓撲能否給出 9 味之 0 參數索引**，令質量讀出 `dev ≤ 1%`（全 9 味）。

---

## §二 開工前必讀嘅三個數（唔准重算，直接引用）

```
需求下界          8.9773 bit   （= log₂504，M40 R5 機核）
有界族天花板      X_min = 1547.3507（m_t/(M₀·4)，γ ≤ B = 4）
無界族成本        W(k)：32.265 bit（K_min = 11）｜k³：75.7｜球面 l：86.8
```

[M₀ = 0.0279009145112 GeV（M1 §八 T1）]

---

## §三 陷阱（已用血換返嚟，唔好重踩）

1. **唔可以再掃 γ-格族** —— M40 R2／R5 已封（E = 17.3／1314／10.9）。任何「γ 上揀模」之動作皆重推。
2. **唔可以用擬合改善作證據** —— M40 R12：球面譜 2/9 失敗，但同參數數嘅 `k³` 族 0/9 失敗。**每輪必附對照族**。
3. **唔可以隱藏逐味選擇成本** —— 每味揀一個標籤 = log₂#labels；9 味 = 9×。凡「有位無填法」即死。
4. **唔可以升維度當升級** —— S² 之 `b₁ = 0` ⟹ 0 bit（R12）；`b₁` 增加喺固定 88 站下係「位元換模數」（R13）。
5. **唔可以跨版本** —— v11 前件只用 v11；`register.py read-gate` 會攔 v11 引用 v10 內容。
6. **唔可以喺 M40／他 M 目錄寫檔** —— 跨 M 只經 register（handoff／note）。

---

## §四 建議第一步（只係建議，唔係判準）

```
1. 先讀 𝒯 = K_chain ⊗ K_tree 之定義出處（M18 docs/01–05、M37 docs/04 §4 有 K_tree 之出現方式）
2. 寫 docs/01_prereg.md：H1（樹側離散容量）／H2（索引強逼性）／H3（讀出形態）＋三條判死條件
3. 先算 H1 之「可區分標籤數」——若 < 9，M 即刻收（終局判詞）
4. H1 過 ⟹ 做 H2：枚舉 canonical 映射，逐一報成本；有逐味選擇者直接標成本唔標預言
5. H2 過 ⟹ H3：讀出 + 對照族 + 樣本外檢驗
```

---

## §五 交付門檻（摘要）

```
mpmath dps ≥ 40（1e53 級量需 90）｜每結論一支腳本｜logs append-only（首版錯保留 XXa_）
final_result.md 用 RESULT_TEMPLATE（四態 emoji、禁歷史敘事）
register：state=registered → partial → closed；跨 M 只經 handoff
```

---

## §六 狀態

```
register  v11.0/M44  state=registered  verdict=-  flags=opened-only; no-derivation
docs/ scripts/ data/  全空（本 session 只開不推）
```