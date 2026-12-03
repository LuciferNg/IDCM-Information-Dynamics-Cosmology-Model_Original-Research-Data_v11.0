# M1 docs/11 — audit-verify 報告（本輪：腳本鏈／文檔／斷鏈／四件套）

**日期**：2026-11-22｜**方式**：`idcm-audit-verify` §2.4／§3.1／§8
**腳本**：`scripts/l1_reproducibility.py`、`scripts/l2_independent_verify.py`、`scripts/l3_doc_crosscheck.py`、`scripts/audit_chain.py`、`scripts/05_doc_consistency.py`

---

## §1 四數（三層驗證 ＋ audit）

| 層 | 內容 | 結果 |
|:--|:--|:--|
| **L1** | 11 支數值／生成腳本各跑兩次，`rc=0` 且 stdout byte-identical | **11/11 PASS** |
| **L2** | 由 `data/inputs.json` 原始量獨立重推（禁 import L1、禁讀 docs） | **9/9 PASS** |
| **L3** | 文檔 51 條 headline 數字 ↔ L2（唯讀） | **51/51 PASS** |
| **audit** | §3.1 六項核對 ＋ 斷鏈 ＋ 四件套 ＋ 正典常數一致 | **12/12 PASS** |
| 附加 | 文檔↔數據逐數對帳（`scripts/05`） | **207/207 PASS** |
| 附加 | 四件套狀態一致（fourdoc_sync.py（skill 工具）） | **✅ partial × 4** |

---

## §2 §3.1 六項核對之實作結果

| # | 核對 | 結果 |
|:-:|:--|:--|
| ① | 腳本集對稱（磁碟 ↔ `01_problem_record.md` 機器生成塊） | ✅ 15 支全列（含 L1/L2/L3/audit） |
| ② | 逆向綁定（每個 `data/*.json` 有 producer；每份 docs 綁產物） | ✅ 12 json 零孤兒；`docs/07` 屬 register-backed（明文豁免） |
| ③ | 路徑衛生（`/tmp`、`.hermes/cache`…） | ✅ 0 命中（偵測器自身已排除） |
| ④ | 產物綁定（宣告輸檔存在） | ✅ 0 缺 |
| ⑤ | inline 幽靈推導 | ✅ 全部計算腳本皆落碟（`05`／`10` 為檢查／生成器，明文例外） |
| ⑥ | driver | ✅ 含 `OMP_NUM_THREADS=1`；次序 L1→…→L2→L3→05→audit |
| ⑦ | 文檔互引斷鏈 | ✅ 0 條（跨 M 引用已改相對路徑） |
| ⑧ | 四件套齊備 | ✅（`final_result.md` 本輪新建） |
| ⑨ | L1 內嵌常數 == `data/inputs.json` | ✅（`M₀`、`m_c` 逐支核） |

---

## §3 本輪揭出並修正之實質缺陷

| # | 缺陷 | 證據 | 處置 |
|:-:|:--|:--|:--|
| **F1** | **輸入無單一正典**：L2 首版用 `m_c = 1270 MeV`，與 L1 內嵌 `1273.0` 不合 ⟹ c 之 `m/M₀` 45.5182 vs 45.6257（0.24 %）、ρ(k*) 5135 vs 4285 | L2 首跑 vs `data/01_multiplicity.json` | 建 `data/inputs.json`（原始量正典）；L2 改由該檔起算；audit ⑨ 加閘（內嵌常數 ≠ 正典即 FAIL） |
| **F2** | **量綱錯配（比率 vs 百分比）**：文檔用 `%`，L2 存 fraction ⟹ L3 首版 20 條假 FAIL | `data/run_l3.log`（首版） | L2 增 `*_pct` 衍生 key；L3 tokenizer 加千分位歸一；L3 由 32/51 → **51/51** |
| **F3** | **`final_result.md` 缺失**（四件套不全） | audit ⑧ | 依 RESULT_TEMPLATE.md 新建（只存結果態） |
| **F4** | **文檔互引斷鏈 10 條**（跨 M 引用寫成裸 `docs/NN`） | doc_ref_number_sweep.py（skill 工具） | 改相對路徑 `../mN_*/docs/NN`；斷鏈 0 |
| **F5** | **`k_min` 語義歧義**：容量門檻（`λ_max(k) ≥ t`）與「最小有解支撐」（`ρ > 0`）混用 | L2 `kcap` vs `kstar` | 全線拆為 `k_cap`／`k*`；`docs/10 §3` 兩欄並列 |
| **F6** | README 超出 60 行上限（104 行）且塞入歷史敘述 | `fourdoc_sync`／§0 規範 | 重寫至 ≤60 行（只留狀態、關鍵數、契約、禁區、觸發器） |

> F1 係典型「**上游輸入身份閘**」個案：若只跑 L1 雙跑＋L2 自洽，兩邊會各自一致地錯，L3 亦全綠。本輪因 L2 由原始量起算並與 L1 內嵌常數對撞才暴露。

---

## §4 未修（明文保留）

| 項 | 理由 |
|:--|:--|
| `docs/07` 之 register 計數（3565 行、入境 1 條） | 屬**歷史事實**（當時快照）；本輪現值 4372 行、入境 7 條，已於 `docs/09`／`docs/12` 記錄現狀，不改原文（append-only） |
| `docs/05`／`docs/06`／`docs/08` 之舊審計數（89/89、171/171） | 同上：該輪水位；現行水位以 `docs/11`（本檔）為權威 |
| `docs/02` 之 MC 數字（null mean 26.58、p=0.113） | 由 L1 `scripts/02_mc_null.py` 固定 seed 產出，屬 L1 域；L2 不重跑 Monte-Carlo（避免 double counting 同一隨機流） |

---

## §5 交付位置

- 本檔 `docs/11_audit_verify_report.md`
- 機器產物：`data/l1_reproducibility.json`、`data/l2_independent_verify.json`、`data/l3_doc_crosscheck.json`、`data/audit_chain.json`
- 正典數值表：`docs/10_canonical_values.md`（由 `scripts/09_canon_table.py` 生成）
- 四數已同步至 `01_problem_record.md` §十五（水位）與 register note

**基線刷新（2026-11-22 19:35）**：`data/l1_reproducibility.json` 於 L1 重跑後與 19:25 快照不同 byte —— 差源唯一 = `scripts/05_doc_consistency.py` 之 claim 數由 208 改 207（README 精簡後移除 m_p claim），該行 stdout md5 記錄 `59418974113c891f` 與現行輸出一致、11 行 `identical` 為真、`n_fail=0` ⟹ 屬**輸入側變更**而非數值漂移。現行基線：`data/sha_baseline.sha`（13/13 OK）。

---

## §6 R4／R5 建鏈（2026-12-01，append）

```
新增腳本：scripts/13_residual_push2.py（13/13）｜scripts/14_coverage_tail.py（6/6）
新增數據：data/18_residual_push2.json｜data/19_coverage_tail.json
新增文檔：docs/17_residual_push_r4.md｜docs/18_coverage_tail_r5.md
四數：L1 14/14（R4 後）→ 15/15（R5 後）｜L2 10/10｜L3 57/57｜audit 12/12
數字追溯：trace_sweep 0 孤兒（448 tokens／22 檔）
```

**代價註記**：`scripts/14` 單跑 10–20 min（K≤9 全和集 9.33e8 元素、峰值約 8 GB）⟹ L1 全鏈時間由約 25 min 增至約 55 min；已記入 `docs/14 §7` 紀律。`scripts/13` 單跑 6–12 min。

---

## §7 L1 十六支全綠（2026-12-03 20:43:21，`L1_RC=0`）

```
L1 RESULT: 16/16 PASS   （scripts 00–15 各跑兩次、stdout byte-identical）
L2 10/10｜L3 57/57｜audit 12/12｜docs↔data 207/207｜trace_sweep 0 孤兒（516 tokens／23 檔）
```

**取證過程（如實留檔）**：本輪之前共 **五度** 因外部並行負載（他 session 之十二 worker，各約六成 CPU）令單支低至 2 % CPU 而中斷：

| 輪 | 中斷點 | 原因 | 處置 |
|--:|:--|:--|:--|
| 1 | `scripts/13` 之一跑 | `rc=None`／`TIMEOUT` 1800 s | 限時 1800→3600（提高限時，未放寬判據） |
| 2 | `scripts/11` | 56 min 僅 4.7 % CPU | 3600→7200；清我方孤兒進程 |
| 3 | 同上 | 負載升至 27 | 7200→21600 |
| 4 | `scripts/13` 一跑 5.6 h 未完 | 逾 21600 s | 21600→86400 |
| 5 | —— | **完成** | 16/16 PASS |

單支實耗（負載下）：`11` 一對 7.9 h；`13` 一對 22.6 h；`14` 一對約 23 h。全程無跳支、無改判據、無改 data。
