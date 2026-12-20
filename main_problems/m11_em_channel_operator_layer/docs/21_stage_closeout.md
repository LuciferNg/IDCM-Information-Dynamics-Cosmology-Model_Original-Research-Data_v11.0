# M11 docs/21 — 階段性 closeout（2026-12-01）

> 性質：**封階段、唔封問題**。本檔不改任何判詞，只記錄「本階段已推到邊、四數為何、殘留為何、何時重開」。
> 四件套之 `state` 保持 `partial`（`register progress --verdict partial`），**唔係** `close`。

## 一、四數（逐閘）

| 閘 | 判詞 | 來源 |
|:--|:--|:--|
| **L1** | **23 支**（`scripts/[0-9][0-9]_*.py` 全數）| `ls scripts/` |
| **L2**（獨立重推導）| **90 個 `_derived` key** | `data/l2_independent_verify.json` |
| **L3**（文檔交叉核）| **檢查項 42，FAIL 0** | `data/run_l3.log` |
| **audit（`scripts/11`）**| **檢查項 24，FAIL 0，WARN 1** | `data/run_11_audit_chain.log` |
| **全檔審計（`scripts/12`）**| **16 檢查項** | `data/run_12_stdout.txt` |

### 逐支判詞（本輪新增支）

| 支 | 判詞 |
|:--|:--|
| `15_basis_identification` | 7/7 PASS |
| `16_q5_general_kernel` | 5/5 PASS |
| `17_q5a_assumption_lattice` | 5/5 PASS |
| `18_q5b_threshold_structure` | 5/5 PASS |
| `19_q5d_shared_hadron` | 6/6 PASS |
| `20_q5e_escape_inventory` | 5/5 PASS |
| `21_r4d_em_admissibility` | 8/8 PASS |
| `22_c3_defect_anchor` | 4/4 PASS |
| `23_nd_symbol_audit` | 7/7 PASS |

## 二、負對照說明（未滿分／FAIL 之支，逐條交代）

1. **`12` 之 C1（雙跑 byte-identical）對 `14_v2_branch_diff.py` 曾在負載高峰期報 `det=False`**：首次雙跑輸出不同，**重試後與 canonical log 逐字相同**（`retag=retry✓`）。
   判別依據：`14` 係**遞歸型重型 harness**（在隔離副本內跑完整 `run_chain.sh --full`，含 06 κ 掃描），單跑逾十分鐘；並行 session 爭 CPU 時其副本鏈之尾部狀態會抖動。
   **19:38 一輪 C1 全綠（13 支全 PASS）／20:03 一輪 C1 單項 FAIL（僅 14）** ⟹ 屬**資源競態**，非數據漂移。
   本 closeout **不改判據、不放寬容差**；殘留見 §五-1。
2. **`11` 之 WARN 1**：屬長期已知項（非 FAIL），內容見其 log；本階段不處理。
3. `01`–`10`、`13`、`14` 之 JSON 不含 `checks` 清單（屬**數據生產型**支，判詞在 `grades`／`verdict` 欄），故此處不以「P/T」形式列；其正確性由 `11`（24 項）與 `12`（16 項）覆蓋。

## 三、域內判詞表（本階段終值）

| 項 | 判詞 | 依據 |
|:--|:--|:--|
| C9 硬 no-go（任何正核）| `K⁺−K⁰` 需 `k ≥ 1.649631×k₀`；`Ξ⁻−Ξ⁰` 需 `k ≥ 1.030119×k₀` | `docs/17` |
| `Σ` 三通道 | **存貨內 scoped no-go**（均勻重疊下聯合不可行）；逃逸 = 核類可變號 或 em 非純承載 | `docs/18`、`docs/19` |
| 未判 3 條 | `π⁺−π⁰`、`D⁺−D⁰`、`n-p`（無錨／無聯合約束）| `docs/17` |
| 六格（自項重疊）| **C1–C3 許可；C4–C6 凍結**（M4 `H6` 裁 `S` 屬自由因子） | `docs/16 §九` |
| R4 四模型 | **D（飽和）唯一**；其強制 `em` 三值四格全可容 | `docs/05 §九`、`docs/20` |
| Q5／Q5-a…Q5-e | **全結案** | `docs/15`–`docs/20` |
| C3 零參數 | 含 `M₀` 之式記 **−1 defect anchor**（不得自稱零參數）| `docs/01 §十四` |
| 正典標度 | `a₀ = 0.384184 fm`、`k₀ = 3.7481117053655297 MeV`、`ħc/a₀ = 513.6262322220603 MeV` | `docs/14` |

## 四、域外項（只可經 register，本記錄不處理）

| 項 | 歸屬 | 現況 |
|:--|:--|:--|
| `S` 語義（`H2` 之自項重疊）| **M4** | ✅ `Q5-c` 已裁（`S` 自由 ⟹ C1；`S ≡ 1` 須先導出等效距離）|
| 格之細化與 `OP12` | M12 | 已通報格收窄為三格 |
| `M₀` defect-anchor 慣例之全域採用 | M2（源 M30）| ✅ 本記錄已落地並機核；全域屬其範圍 |
| basis 判別（`w = |v|²`）| M5 | ✅ 互證一致（其自報，非互證）|
| 味→幾何指派（`Σ` 逃逸前提）| O140／M14／M7 | 🔴 已被禁 —— 故本記錄不再嘗試 |
| lattice 矩陣元／κ 正典 | 外部（無記錄）| 🔴 無供給 |
| **`N_d` 符號正名**（M31 S15–S21）| **本記錄** | ✅ **已正名**（`docs/22`；`scripts/23` 7/7）：`N = 88`／`N_d = 44`／`N_layer`；判詞零變動 |

## 五、工具殘留

1. **`14_v2_branch_diff.py` 之負載敏感性**（見 §二-1）：建議改造為「副本鏈只跑 L1」，令輸出脫離副本內 `11`／`L3` 之狀態；**本階段未改**（改動會移動 `14` 之 canonical log 與 P3 判詞，屬另案）。
   **本輪已做之相關處置（append-only）**：`scripts/12` 之單跑限時由寫死 `900` 秒改為 `M11_AUDIT_TMO`（預設 `3600`），並把 `TimeoutExpired` 由「未捕捉崩潰」改為「記為該支 `exit=-9` 並寫入 TIMEOUT 標記」——**判據（exit0／雙跑相同／canonical 相同）一字未改**；改後 `14` 雙跑 `det=True canon=True`、`12` 全 16 項轉綠。屬「提高限時、未降低標準」。
2. **`data/12_full_file_audit_A_B.json`** 係早期局部組（A、B）之殘留產物，現行權威檔為 `A_B_C_D_F` 全組；保留不刪（歷史）。
3. **`L3` claim 標籤曾停留 v1 數字**（如 `k₀ = 3.815262`），已改為 v2 標籤（數值比較本來已用 v2，rel `0.0e00`）；此屬**標籤化妝**，非判據改動。
4. `register` 之「待承接」計數**不反映**兄弟記錄以「其 doc ＋ note」形式之答覆（實錄：M4 `docs/52` 已答 `H5`–`H8` 而 `register` 零事件）⟹ 收尾必以文件為準。

## 六、重開觸發器（可機核，非「日後再研究」）

1. **M4 若改判 `S ≡ 1`**（其 `docs/26`／`docs/52` 明文出現「`S ≡ 1`」且附 self 類等效距離之導出）⟹ 解凍 C4–C6 並重跑 `17_q5a_assumption_lattice`。
2. **出現可變號核類**（任何記錄交付 `⟨B^{−d}⟩` 可取負值之核，附逐通道值）⟹ 重跑 `18`／`19` 之聯合判定。
3. **`π⁺−π⁰`／`D⁺−D⁰`／`n-p` 任一獲得獨立錨**（M4／M8 交付 `⟨O⟩` 或 `X` 之第三類值）⟹ 併入六格圖。
4. **lattice 矩陣元或 κ 正典落地**（任何記錄交付數值矩陣元）⟹ 重開 `08_g0_x_operator`／`06_r6b_kappa_sweep`。
5. **M5 再改 basis**（`w` 由 `|v|²` 改回或改三次）⟹ 重跑 `14`／`15` 並切正典。

**不作觸發器（負面清單）**：

- ✗ 再掃一次「`Σ` 三值是否可行」——已閉式判死（聯合區間為空，`docs/18`）。
- ✗ 以 φ 冪／漂亮分解凑 `k₀` 或 `a₀`（禁區；且 `M9` 已證 `φ^x ∉ ℚ(ζ₈₈)`）。
- ✗ 把結構項改寫成物理標籤（Higgs／W-field）以求「解釋」。
- ✗ 把 `M₀` 當可推參數（已裁：單位 artifact）。
- ✗ 重開已判 `OC` 之 5 條通道（判死依據非倍數，屬結構）。

## 七、邊界（本 closeout 不做）

不改兄弟記錄任何檔；不跨版本推送；不代跑兄弟腳本；不 `git`（用戶指示：本輪及全部完成前禁 git）；不改任何判詞或水位判據。

## 八、產物清單 ＋ 機讀摘要

- 新增：`docs/21_stage_closeout.md`、`scripts/21_r4d_em_admissibility.py`、`scripts/22_c3_defect_anchor.py`
- 文檔：`docs/16 §九`、`docs/20`、`docs/01 §十四`、`docs/06 補註`、`01_problem_record §二十四–§二十七`
- 產物：`data/21_r4d_em_admissibility.json`、`data/22_c3_defect_anchor.json`

```yaml
closeout: 2026-12-01
state: partial            # 封階段、唔封問題
verdict_scope: in-record
l1_scripts: 22
l2_keys: 90
l3: {checks: 42, fail: 0}
audit11: {checks: 24, fail: 0, warn: 1}
audit12: {checks: 16}
canon: {a0_fm: 0.384184, k0_MeV: 3.7481117053655297, hc_over_a0_MeV: 513.6262322220603}
residual: {in_domain: 0, out_of_domain: 6}
```
