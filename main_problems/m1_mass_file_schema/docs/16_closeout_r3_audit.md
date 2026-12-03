# M1 docs/16 — 本輪（八步收尾 R3）審計報告

**日期**：2026-12-01｜**範圍**：本對話框全部 sessions 之推導鏈（腳本 → data → docs → 四件套）
**判據**：`scripts/l1_reproducibility.py`、`scripts/l2_independent_verify.py`、`scripts/l3_doc_crosscheck.py`、`scripts/audit_chain.py`、`scripts/05_doc_consistency.py`、skill 之 trace_sweep.py（skill 工具）

---

## §1 四數（本輪）

| 層 | 內容 | 結果 |
|:--|:--|:--|
| **L1** | 13 支數值／生成腳本各跑兩次（R4／R5 後已增至 15 支；見 `docs/18`）、`rc` 相同且 stdout byte-identical | **13/13** |
| **L2** | 由 `data/inputs.json` 原始量獨立重推（禁 import L1、禁讀 docs） | **10/10**（126 keys） |
| **L3** | 文檔 headline 數字 ↔ L2（唯讀） | **57/57** |
| **audit** | 結構六項 ＋ 斷鏈 ＋ 四件套 ＋ 正典常數 ＋ 產物綁定 | **12/12** |
| 附加 | 文檔↔數據逐數對帳（`scripts/05`） | **207/207** |
| 附加 | 全 docs 數字追溯（`trace_sweep`） | **0 孤兒**（386 tokens／19 檔） |
| 附加 | 四件套狀態一致 | **partial × 4** |

---

## §2 本輪揭出並修正（R3）

| # | 項 | 證據 | 處置 |
|:-:|:--|:--|:--|
| **R3-1** | **`γ₂` 文檔值錯**：`docs/05` 寫 `0.0203661`，真值 `0.0203571162381345`（差 0.044 %）；連帶 `γ₁+γ₂` 寫 `0.0254621` | 新支 `scripts/12_reference_values.py` 由 `4sin²(nπ/88)` 重算 | 改為 `0.0203571`／`0.025452887018`；結論（e 無二值解，+39 %）不變 |
| **R3-2** | **容量 `90M₀` 位數錯**：`docs/09` 寫 `2511.082350`，真值 `2511.082306008` | 同上（`Σγ·M₀`） | 改為 `2511.082306008` |
| **R3-3** | **docs/06 六含量 dev 欄錯位**：`r_t` 之 dev 寫 `0.9386`（原值），中途一度誤改為 τ 之 `0.937191` | `data/06` `targets.r_t.single_mode_best.dev = 0.938558` | 對齊為 `0.938558`；另 `0.9331→0.933128`、`0.8393→0.839345`、`9.466e-01→0.946601` |
| **R3-4** | **文檔圓整致不可追溯**：52 個 ≥4 位小數值以四捨五入寫入，非 data 字串之子串 | `trace_sweep` 首跑 52 孤兒 | 以 data 原字串取代（單次 `re.sub`，262 處）；`docs/10` 之 `singlemode_dev` 欄改讀 L2 `*_pct` 前綴；`docs/03` 之 `7.6101e−04`／`9.6472e−04` 改寫 decimal 形 |
| **R3-5** | **衍生純量未落盤**（γ 全表、`λ_max(k)`、`b/28.5`、六含量 ε-容差、`‖P²−P‖`、partial 被迫之 abs dev） | `trace_sweep` 孤兒 | 新支 `scripts/12_reference_values.py` → `data/16_reference_values.json`（4/4 PASS） |
| **R3-6** | **已廢值無家**（`1.220910e22` CODATA-2014、`45.5182` c=1270 MeV 之 `m/M₀`） | 同上 | 建 `data/17_retired_values.json`（值／新值／成因） |
| **R3-7** | **跨記錄外部數值無家**（M11 z、M19 dev/比值、M15 掃描數、M13 帶寬） | `docs/15` | 建 `data/15_cross_record_quotes.json`（值＋source＋`rederived:false`） |
| **R3-8** | **`docs/14` 裸檔名致 19 條假斷鏈** | audit ⑦ | 全數加 `scripts/` 前綴；05 之對帳彙總 log（不存在）改 `data/run_05_doc_consistency.log` |
| **R3-9** | **audit ⑨ 誤報**：`scripts/11` 之 σ 表（`"c": "11.0"`）被當質量表 | audit ⑨ | 判別式改「`"t"` 值 ≥ 1e4 MeV」；另 `RAW_INPUTS` 擴至 `15/17` 兩策展登記檔 |
| **R3-10** | **`scripts/09` 缺 `mpmath` import、dev 位數不足** | 生成器首跑 `NameError` | 補 import；dev 欄改 8 位源字串前綴 |

**數值層判定**：R3-1／R3-2 為**真值修正**（0.044 %／0.0018 %），不涉本 M 任何判詞翻轉；R3-3～R3-10 為可追溯性／口徑修正。

---

## §3 八步對照

| 步 | 交付 | 位置 |
|:-:|:--|:--|
| ① | 腳本清冊（13 正典 ＋ 5 harness ＋ 1 oneoff）＋缺口聲明 | `docs/14_scripts_manifest.md`、`scripts/oneoff/watermark.py` |
| ② | 四數 13/13・10/10・57/57・12/12 | 本檔 §1、`data/l1..l3`、`data/audit_chain.json` |
| ③ | `trace_sweep` **0 孤兒**；斷鏈 0；R3-1／R3-2 真值修正；下游影響見 §4 | 本檔 §2、§4 |
| ④ | 入向 12 條（11 handed_off ＋ 1 merged）審計 | `docs/15`、§5 |
| ⑤ | 6 個來源全部 `handoff` 回執（非 note） | register：M11／M13／M15／M19／M6／M2 |
| ⑥ | 交付後重跑四數；下游影響判定 | §3、§4 |
| ⑦ | 四件套同步（含 `§十六` 更正節、水位機器化） | `README`／`01_problem_record`／`SESSION_START`／`final_result` |
| ⑧ | 殘留整理（OA 4/4 閉、OB1 閉、OB2 活）＋新開放 | `docs/12`、§6 |

---

## §4 下游影響（本輪）

| 對象 | 影響 | 處置 |
|:--|:--|:--|
| **M11** | 其裁決改變本 M R6 觸發器狀態（非本 M 改其數） | 只 register 回執；本 M 檔已更新 |
| **M6** | 其措辭更正（44/44→43/43） | 本 M `§十六 C1` append；零重算 |
| **M19／M15／M13／M2** | 口徑／時點／回執型 | 本 M `§十六 C3～C5`；零重算 |
| 兄弟記錄引用本 M `docs/08`（M2／M13／M14） | coverage 閘未變（`k ≤ 2` under uniform）⟹ **無需重算** | 不改其檔 |
| 本 M 之 `docs/05`、`docs/06`、`docs/09`、`docs/10` 數字修正 | 屬本 M 內部；判詞不變 | 已修正 ＋ 本檔記錄 |

**結論**：本輪零判詞翻轉；下游零重算（唯一狀態變化 = R6 觸發器① 由「待 M11」轉「已封閉」）。

---

## §5 register 待承接說明

`status --pid M1` 顯示 **待承接 1**，該條為 `2026-10-20 merged`（`m1 → M1`）之**遷移事件**：無 ask、無 ref，且來源 pid `m1` 未註冊（`register.py handoff --target-pid m1` 回 `m1 not registered`）⟹ **結構上無從回執**。實質待承接（handed_off 類）= **0**（11 條全 `[已回應]`）。

---

## §6 殘留與新開放

- 本 M 內 **OA 4/4 閉**（`docs/13`）。
- **OB1 閉**（M11 裁決「無」⟹ R6 觸發器① 封閉）。
- **OB2 仍活**（M5 多體合成律）；**OB6**（M12 ρ 閘採納）狀態未變。
- **新開放（本輪）**：
  - **OB8**：`n_q` 獨立量度之實驗通道 —— M11 指定形式為 lattice isovector scalar 矩陣元（`Σ⁰−Σ⁺`、`Σ⁻−Σ⁺`、`D⁺−D⁰`）；本 M 不可推，只可 register 待外部。
  - **OB9**：`M₀` 之獨立錨定（M19 之 OB7 發還）—— 屬 M6／M8 域；本 M 之 `M₀` 為輸入單位，若上游錨定落地，本 M 之「單模零實例」與判別力梯度須重評（觸發式已寫入 `docs/02` 附註）。
- **下一刀最值博**：OB2（M5 份額規則）—— 若 M5 給出多體合成律，R6 可實質重開；否則 R6 由「雙層 no-go」定為終局。

---

## §7 觀察到之併發

審計期間觀察到 `bash scripts/run_chain.sh --full`（PID 49079）在**同一記錄目錄**執行，非本 session 所起（本 session 只跑 `--run` 與單支腳本）。依 skill「同一記錄同一時間只准一個 driver」紀律：**未殺該進程、未改其輸出**，本輪四數以單支重跑為準；該 driver 若日後落盤日誌，可能與本輪 `data/run_*.log` 時序交錯，讀取時以 JSON 與本檔四數為準。