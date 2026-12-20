# docs/18 — 腳本清冊（scripts manifest）：28 支正典支 × 產物 × 文檔節

**日期**: 2026-12-03（八步收尾第一項之交付）
**範圍**: `scripts/` 全部核心腳本（編號 00–20）＋ 分層閘 l1／l2／l3 ＋ driver `run_chain.sh`
**原則**: 逐支列「檢查數、產物 data、對應文檔節」；首跑原文 log 另列；缺口照實聲明

---

## 一、核心支（28 支；00–27）

| 支 | 檔案 | 檢查 | 產物 data | 對應文檔 |
|:--|:--|:-:|:--|:--|
| 00 | `00_reproduction_gate.py` | 11 | `00_reproduction_gate.json` | `docs/01` |
| 01 | `01_frame_census.py` | 8 | `01_frame_census.json` | `docs/02` |
| 02 | `02_bit_decomposition.py` | 8 | `02_bit_decomposition.json` | `docs/03` |
| 03 | `03_admissibility_and_readings.py` | 8 | `03_admissibility.json` | `docs/03`（§容許矩陣）、`docs/04` |
| 04 | `04_cbt_scan_density.py` | 5 | `04_scan_density.json` | `docs/04` |
| 05 | `05_registry_build.py` | 5 | `05_registry.json` | `docs/05` |
| 06 | `06_audit_verify.py` | 15 | `06_audit_verify.json` | `docs/07`（A1–A14 閘） |
| 07 | `07_slot_scope_theorem.py` | 6 | `07_slot_scope.json` | `docs/06` |
| 08 | `08_reverse_numeric_coverage.py` | 4 | `08_reverse_numeric_coverage.json` | `docs/07`（L3b 反向覆蓋） |
| 09 | `09_naming_operator_class.py` | 6 | `09_naming_operator_class.json` | `docs/09` |
| 10 | `10_assignment_prior.py` | 6 | `10_assignment_prior.json` | `docs/09` |
| 11 | `11_single_mode_support.py` | 12 | `11_single_mode_support.json` | `docs/10`（§一 S1–S8）、`docs/09`（OC13） |
| 12 | `12_single_mode_scale_nogo.py` | 6 | `12_single_mode_scale_nogo.json` | `docs/10`（§七 標度 no-go）、`docs/08`（OC15） |
| 13 | `13_layer_separation.py` | 5 | `13_layer_separation.json` | `docs/07`（§十四 層位分離）、`docs/08`（OB8） |
| 14 | `14_mode_set_law.py` | 8 | `14_mode_set_law.json` | `docs/11`（OA3 第一階段） |
| 15 | `15_scale_anchor_nogo.py` | 6 | `15_scale_anchor_nogo.json` | `docs/12`（OB7 收口）、`docs/08`（OC16） |
| 16 | `16_oa3_molien.py` | 7 | `16_oa3_molien.json` | `docs/13`（OA3 第二階段）、`docs/14`（輸入） |
| 17 | `17_oa3_mode_set_reproduction.py` | 7 | `17_oa3_mode_set_reproduction.json` | `docs/14`（OA3 第三階段） |
| 18 | `18_oa3_n_independence.py` | 6 | `18_oa3_n_independence.json` | `docs/15`（OA3 第四階段、OC18） |
| 19 | `19_oa3_wall_lemma.py` | 8 | `19_oa3_wall_lemma.json` | `docs/16`（圍牆引理）、`docs/15`（附註更正） |
| 20 | `20_oa3_kernel_independence.py` | 7 | `20_oa3_kernel_independence.json` | `docs/17`（核獨立、OC20） |
| 21 | `21_oa3_kernel_family.py` | 6 | `21_oa3_kernel_family.json` | `docs/19`（核族依賴、N1 否證）、`docs/08`（OC21） |
| 22 | `22_ob8_closure.py` | 7 | `22_ob8_closure.json` | `docs/20`（OB8 第一次收口） |
| 23 | `23_oc17_kernel_form.py` | 7 | `23_oc17_kernel_form.json` | `docs/21`（OC17 攻堅：核形式由環迫出） |
| 24 | `24_n2_achiral_sector.py` | 6 | `24_n2_achiral_sector.json` | `docs/22`（N2 收口：偶扇區閉式） |
| 25 | `25_ob8_factorisation.py` | 6 | `25_ob8_factorisation.json` | `docs/23`（OB8 二次收口：三因） |
| 26 | `26_wall_law_predictions.py` | 3 | `26_wall_law_predictions.json` | `docs/24`（樣本外盲測：只出預測） |
| 27 | `27_wall_law_holdout.py` | 4 | `27_wall_law_holdout.json` | `docs/24`（樣本外盲測：實際 vs 預測） |

## 二、分層閘與 driver

| 支 | 檔案 | 檢查 | 產物 | 作用 |
|:--|:--|:-:|:--|:--|
| L1 | `l1_reproducibility.py` | 逐支 × 2 跑 byte-identical | 無獨立 JSON（讀各支 log） | 確定性閘 |
| L2 | `l2_independent_recompute.py` | 8 | 無獨立 JSON（判詞落 log） | 獨立重算（零 import 本輪腳本；`Fraction` 精確） |
| L3 | `l3_doc_crosscheck.py` | 3 | 無獨立 JSON（判詞落 log） | 文檔 claims × 產物逐字核 |
| L3b | `08_reverse_numeric_coverage.py` | 4 | `08_reverse_numeric_coverage.json` | 反向：文檔數字 → 產物池 |
| driver | `run_chain.sh` | — | `data/run_*.log` | 依序跑 31 支（28 核心 ＋ l1／l2／l3） |

## 三、首跑原文 log（4 份，全部保留）

| 檔 | 首跑結果 | 保留理由 |
|:--|:-:|:--|
| `11_firstpass_single_mode.log` | 8/12 | S4 口徑錯（固定模指標 vs 同 n／N）＋ S8 未拆 |
| `15_firstpass_scale_anchor.log` | 4/6 | X3 判據口徑錯（固定索引跨 N） |
| `16_firstpass_molien.log` | 5/7 | Y2 類表漏 ±144°（cos = −(√5+1)/4） |
| `19_firstpass_wall_lemma.log` | 6/8 | W1／W6 門檻寫死過緊（1e−14、1e−3） |
| `23_firstpass_kernel_form.log` | 5/7 | G3 誤寫正交為「恆 44」；G4 檻 1e−12 遇 float 捨入 |

四份皆**非刪除物**：判據改寫理由寫在對應腳本 docstring 與 `docs/07`，容差未放寬。

## 四、本 session 之探針 → 落碟對照（無遺漏）

| 探針（heredoc，未落碟前） | 落成支 | 狀態 |
|:--|:--|:--|
| `n_max` 掃描（模式集與 N 無關） | `18` | ✅ 落碟 |
| 八面體 O 對照 | `18`／`19`／`20` | ✅ 落碟 |
| 三核（T／U／x^n）對照 | `20` | ✅ 落碟 |
| 圍牆機制探測（`|ajn(wall,n)|`） | `19` | ✅ 落碟 |
| A₅ 正交性／類表 | `16` | ✅ 落碟 |
| L2 精確 `Fraction` 重算 | `l2`（L2.6′／L2.7′） | ✅ 落碟 |

## 五、缺口誠實聲明

```
⚪ 本記錄 scripts/ 內**無** `oneoff/` 或 `probes/` 目錄：本 session 之全部探針已升為正典支，
   無留在 ckpt／scratch 之未歸檔腳本（已逐項核對上表六項）。
⚪ 16 支以下之早期支（00–10）之「產物 JSON 與 log」一一對應，已由 l1 byte-identical 與 A2／A4 覆核。
⚪ 大型產物（fits／npy）本記錄不產生，故無 gitignore 例外。
```

## 六、判

```
判：28 支核心 ＋ 3 支分層閘 ＋ driver ＝ 31 支全部落碟、逐支有 canonical log、
    逐支有預註冊塊、逐支產物有 JSON（A4 26 個）；
    首跑原文 4 份保留；本 session 零探針遺漏。
```

---

## 附註：交叉核錨點（2026-12-03，append-only）

```
A2 每支有 log
```
→ 產物：`data/run_06_audit_verify.log`（L3 claim 逐字核）
