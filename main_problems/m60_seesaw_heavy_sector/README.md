# M60 README — see-saw 重微中子扇區

**一句話**：M52 R13 把輕微中子扇區判死（m=0 三重簡併、單凝聚無 CP），但明示未計 see-saw 重扇區；本 M 補此缺口，並問 leptogenesis 所需 CP 可否存在。

| 項 | 內容 |
|:--|:--|
| 上游 | M52 R12-B/R13（Majorana 維數、CP 判死） |
| 缺口類 | 動力學（重扇區結構、CP 源、leptogenesis） |
| 首輪建議 | Q2 最便宜：重扇區 Yukawa 是否亦被迫為實 ⟹ 若係則 CP 不可 |
| 交付 | prereg → scripts → final_result；判否則 handoff 回 M52 |
| 狀態 | registered（只開不推） |

**預期**：多數分支會收 🔴 negative（參數更脹、CP 更難）；價值在於把「未計」變成「已判」。

---

## 收案（2026-12-15，R1 追加；上表原文不動）

**狀態：🔴 negative（已判，非「未算」）。** 三支腳本全綠：01（23/23，CP＋leptogenesis）、
02（14/14，算子空間＋參數帳）、03（獨立審計 40/40）。

```text
Q2 = 是：重扇區同樣被鎖死 —— M_ν(zφ) = z^(2m−k)M_ν(φ) 逐元素精確（6 組合 × 5 複 z，指數尖銳）
Q3 = 不可：ε_i = Σ_j Im[(Y_D†Y_D)_ij²] = 0 精確（存在性＝無）
Q1 = 更差：m_D ≡ 帶電輕子通道、M_N ≡ Majorana 通道 ⟹ 複合非新扇區；全支路 pred < 0（最佳 −2 vs 基線 −3）
```

逃生路線只有 ≥2 flavon（出界，handoff → M58）。詳 `docs/02_r1_result.md`、`final_result.md`。

---

## 範圍更新（R3：M58 回執已收訖）

```text
單凝聚 ⟹ 無 CP                          ＝【定理級】（M60 R1/R2，我方可獨立背書）
多凝聚（≥2 flavon）⟹ 相位可存在，但      ＝【宇宙學判詞，條件式】依 M58 R2＋CMB 界 0.81 MeV
   穩定 ℤ₂ 疇壁 σ^(1/3)=35.15 MeV vs 界 0.81 MeV ⟹ 超 43.4×（σ 超 8.2e4 倍）
⟹ 框架內「味 CP 由結構自發」不可得；δ_CKM／δ_PMNS 必須為【輸入】（與 M50 R45 兩路同結論）
⟹ see-saw 之地位：只作 EFT 展開階入帳，非算子、非新扇區
> ⚠️ **更正（R4）**：上句「非算子」**已推翻** —`sp.cancel` 未加 `extension=True` 遇 √5 係數留假分母。
> R4 三方互核：`det(M_N) | 分子`，`M_ν` 係多項式、`degree = p = 2m−k`（k=2,3,4 皆驗）
> ⟹ `k=0` 與 `k≥1` **一律**落於直接通道空間（全程重參數化）。詳 `docs/09_r4_correction.md`。
> ⚠️ **二次更正（R4 最終）**：上句「一律」**撤回** —— 只在一組係數種子成立（測度零巧合）；
> 兩組獨立種子皆不整除 ⟹ **R2 原判詞成立**（泛型真有理 ⟹ 非算子）。詳 `docs/09`。
我方獨立重建 M58 回執之可重建部分：9/9 PASS（含張力閉式由第一原理積分重建，max rel 2.49e−35）
```

## 檔案索引（現狀）

```text
scripts/  00_a5lib.py（機具庫，29 自檢；可直接執行）
          01_r1_cp_heavy.py（R1：Q2/Q3，23 gates）
          02_r1_operator_space.py（R1：Q1 空間與帳，14 gates）
          03_r1_audit.py（獨立審計，40 gates）
          04_r2_composite.py（R2：複合態，5 gates）
          05_receipt_verify.py（R3：M58 回執核，9 gates）
          07_doc_check.py（文檔層漂移／斷鏈審計）
docs/     01_r1_prereg（凍結）｜02_r1_result｜03_r1_audit｜04_r2_composite
          05_handoff_m58｜06_receipt_m58｜07_residuals｜08_final_audit
data/     01–05、07 JSON（每支腳本一份）
logs/     00–05、07 txt（每支腳本一份，皆帶 SUMMARY 行）
檢查總數：00(29)+01(23)+02(14)+03(40)+04(5)+05(9)＝120 PASS、0 FAIL（不含 07 之文檔層審計）
```
