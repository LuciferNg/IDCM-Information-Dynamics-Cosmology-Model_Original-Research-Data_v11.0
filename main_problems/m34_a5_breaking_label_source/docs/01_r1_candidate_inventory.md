# M34 docs/01 — R1 候選源清點（六候選凍結；逐檔 regex／子串抄實）

**腳本**：`scripts/00_r1_candidate_inventory.py`（**57/57 PASS**，`logs/00.txt`，EXIT=0）
**日期**：2026-11-29
**性質**：純抄實（零數值推導）。所有引文以**子串命中 ＋ 行號 ＋ sha256** 三件套固定 provenance。

---

## §〇 凍結清單（不得增刪）

```
候選清單 sha256 = 0b86cbdbcfc30d79b752ad55e4570ba506e0075bf517a01f4f38c4266f5aa7f4
C1 M12 CY₃ 投影 flavour index
C2 M15「3」之身份（A₅ d_fund／CY₃／B−1）
C3 M20 第三因子（非遞移／非二部／±1 阻挫）
C4 M14 §四十三 味對 Δ 軌道（43 vs 44）
C5 M24 L3 非等變 pushforward（語言工具，非源）
C6 M21 N_d = 44 之群不變量
```

任何後續 session 加／減候選 ⟹ 清單 sha 改變 ⟹ `P3` 機械 FAIL。此設計令「候選清單凍結」
由人工承諾升為**可機檢**約束。

## §一 逐候選抄實表（verbatim ＋ 行號 ＋ sha）

| 候選 | 源檔（sha 前 16） | 抄得之硬事實（逐字） |
|:-:|:--|:--|
| **C1** | `m12/docs/09_r3p1_kappa_blindness.md`（`17ad69984a5a3d9b`） | `「CY₃ 投影層之 flavour index」之答案：該層冇 flavour index`（L70）｜`rank_ℚ(K^(1)) = 2`（L35）｜`x³⁴ (x² − 5)`（L36） |
| C1 | `m12/docs/03_r2_method_gate.md`（`41dcc4bcf7a4d109`） | `A₅ 頂點 × Z₂ 標籤`（L132）｜`0/900 可共存`（L118）｜`30 重 gauge`（L132） |
| C1 | `m12/docs/10_r3p2_frustration_gauge.md`（`233f7a0064757e88`） | `此路作廢`（L29，「阻挫應力算子之譜」） |
| **C2** | `m15/docs/25_a5_sixty_uniqueness.md`（`7dae0ae29f72a2d7`） | `Σd(d−1)= 0 + 6 + 6 + 12 + 20 = 44`（L17）｜`d_fund = 3`（L52）｜`41 ∉` 池（L45） |
| C2 | `m15/docs/06_cy3_verdict.md`（`20459e8cd27809c3`） | `\|χ\|/2 = **62**`（L29）｜`20.67 倍`（L30）｜`CROSS-IMPORT`（L57） |
| C2 | `m15/docs/09_tenth_candidate_ngen_equals_B_minus_1.md`（`6343f5a94ce3498f`） | `本判已被 docs/10 推翻`（L1；`N_gen = B−1` 後驗＋恆真） |
| **C3** | `m20/docs/01_phi_axiom_freeze.md`（`831bbc57a1f23e65`） | `A2 非遞移    Φ ∉ Comm(K)`（L23）｜`A5 帶味`（L26）｜`= {2,3,4}`（L26） |
| C3 | `m20/docs/02_r1r3_results.md`（`ebf4ddf931b84653`） | `Φ = +L_(2,4)`（L12）｜`ρ_d = 85/41`（L13）｜`z = +47.6`（L13） |
| C3 | `m20/docs/03_residual_register.md`（`0e9d858caf005c9f`） | `f(K) = Comm(K)`（L78）｜`3606`（L257）｜`20,700`（L258） |
| **C4** | `m14/docs/49_final_push.md`（`f3fb185d330b6f4b`） | `946 價對 = C(44,2)`（L2021）｜`軌道數 43`（L2022）｜`基數不同 43 vs 44`（L2025）｜`dof = 79,464`（L2048）｜`1.4548`（L2039） |
| **C5** | `m24/docs/03_l3_measure_transport_result.md`（`8da8a042ce7d6a25`） | `命中 **0 / 6**`（L34）｜`塊數不同`（L42）｜`不存在`（L37，序統計型別上不存在） |
| C5 | `m24/docs/09_t3_dof_result.md`（`0f89d7df336d76b0`） | `175 bits`（L29）｜`log₂ = 180.79`（L22） |
| **C6** | `m21/docs/01_a5_census_identity.md`（`cc07cbfe0777c8b2`） | `解集 S = {(1, 3, 3, 4, 5)}`（L43）｜`= 44 = N_d`（L57）｜`249 種`（L107）｜`44 ∤ 60`（L106） |

全部 14 個源檔、31 條 verbatim 命中；`P0–P5` 57 項全 PASS。

## §二 清點之三點即時判（只抄不改判）

```text
① C1 之「CY₃ 投影層 flavour index」係【已判死】項，而非待攻缺口
   —— rank_ℚ = 2、譜 {0³⁴, ±√5} ⟹ 該層最多分辨 2 個態
② C2 之三條讀法已各自降級：d_fund(3) ✅ 有身份但係表示度數；41 無身份；B−1 已撤回
③ C3 之「帶味」唔係結果 —— A5 公理**指定**味站集 {2,3,4} ⟹ 待求之 canonical map
   已在公理內（循環，見 docs/03 §三）
```

## §三 方法記錄

- 每個子串必須在檔內**原樣**出現（不是「意思相近」），命中行全文即時印入 log，供人類對照
  ⟹ 日後上游改檔，sha 變 ⟹ 引文自動失效。
- 本輪**不**抄 M26／M24 之推導過程，只抄「候選源自身」的判死句——避免把上游結論
  當成本輪證據（上游結論只作 §三 前置引述，判詞由 `scripts/01–05` 獨立出）。

## §四 下游

`scripts/02` 以本檔之六候選為輸入寫死「破缺算子 ＋ dof」（docs/03）。
