# M52 R19 預註冊 — 殘留 R-A／R-B／R-C：統一通道法算 m=2,3,4 之【矩陣秩】

> 凍結：2026-12-19（跑之前）。承接 docs/42 殘留 R-A／R-B／R-C。
> 動機：R18 只做 degree 2；docs/11、28、37 之「軸 ⟹ 簡併」措詞因此只能標「未重核」。
> 本輪用 R17 之【通道＋交纏子】法推廣到 m=3、4 與三個扇區，一次過把矩陣秩補齊。

---

## §一 方法（凍結）

```text
對扇區 (r_a, r_b) 與 degree m：
  ① r_a ⊗ r_b = ⊕_r μ_r V_r（本 M 全部 μ_r ≤ 1）
  ② 通道基 A_r（dim d_r，在 r_a ⊗ r_b 內）
  ③ C_r = Sym^m 5 之 isotypic 基（dim n_r·d_r）
  ④ 不變量 ≅ 交纏子 M = R_A(g)ᵀ M R_C(g)（兩個生成元）⟹ 維數 = μ_r·n_r
  ⑤ 求值 Y(φ) = Σ M_{ac} A_a ⟨C_c, φ^⊗m⟩ ⟹ 求值秩（span 維數）與【span 內最大矩陣秩】（9 組係數抽樣）
判準：強制簡併 ⟺ span 內最大矩陣秩 < 3
```

## §二 判準（凍結；先寫死）

```text
V1  交纏子維數 == 既有錨：同 rep m=2,3,4 ⟹ 3/6/12；cross-rep ⟹ 3/6/12；Majorana ⟹ 3/5/10
V2  同 rep m=2 求值秩 = 3/2/2（一般／5-環／3-環）—— 錨定 R11
V3  cross-rep m=2 求值秩 = 3/1/2 —— 錨定 R11
V4  m=2 之矩陣秩 == R18 結果（同 rep 3/3/3、cross-rep 3/1/3、Majorana 3/3/3）
V5  ★ m=3 之矩陣秩（同 rep／cross-rep／Majorana，三點）—— 本輪主結果
V6  ★ m=4 之矩陣秩（同上）—— 本輪主結果
V7  「強制簡併」格清單（矩陣秩 < 3）—— 若只在 cross-rep × 5-環，則 docs/11/28/37 可據此定稿
V8  R-A 部分：Sym^5 5 之 isotypic 維數（特徵標）—— 只給維數，秩留待下輪
```

## §三 禁區

```text
Z1  秩一律以【求值】核；矩陣秩用 ≥9 組整數係數取最大（抽樣只會低估）
Z2  通道基與作用矩陣必須由【顯式】群作用算出（Gram 解），禁假設
Z3  若 V1 之維數 ≠ 錨 ⟹ 報 blocker，禁改錨
Z4  不改任何既有判詞原文；新結果只可作 §附註／新 doc
```

## §四 交付

```text
docs/45（本檔）→ scripts/21_r19_matrix_rank_m34.py → docs/46_r19_result.md
＋ data/21_r19_matrix_rank_m34.json ＋ logs/21_r19_matrix_rank_m34.txt
＋ 受影響文檔（11/28/37/41/42）之 §附註
```
