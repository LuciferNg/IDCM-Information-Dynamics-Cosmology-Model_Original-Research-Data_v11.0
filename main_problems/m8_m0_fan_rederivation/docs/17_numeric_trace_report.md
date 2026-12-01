# M8 docs/17 — 文檔數字追溯分類報告（③ 步）

> 產生：`scripts/17_trace_reconcile.py --emit-report`｜分類總數 551

## §1 分類統計

| 類 | 數 |
|:--|--:|
| `TRACE` | 483 |
| `RECORD-KEEP` | 23 |
| `DOCONLY` | 21 |
| `CROSS` | 7 |
| `EXTERNAL` | 7 |
| `TRUNC` | 6 |
| `HIST` | 4 |

## §2 TRUNC（文檔截短；可升精度修正）

| 檔 | 文檔 token | 來源 data |
|:--|:--|:--|
| `06_r5prime_hierarchy_reduction.md` | `6.417006e9` | 05_hierarchy_reduction.json：6417006419.321625 |
| `07_r6prime_three_input_falsifiability.md` | `0.3683270740` | 06_three_input_falsifiability.json：0.3683270739914212 |
| `09_r8prime_forcing_candidates.md` | `1.44189258884e12` | 08_forcing_candidates.json：1441892588839.605 |
| `11_step_ratio_prereg.md` | `90.00493` | 14_step_ratio.json：90.004928982544310545 |
| `11_step_ratio_prereg.md` | `4.9319` | 14_step_ratio.json：4.9318883 |
| `17_numeric_trace_report.md` | `1.44189258884e12` | 08_forcing_candidates.json：1441892588839.605 |

## §3 豁免宣告（人手核過；原文保留）

| token | 類 | 理由 |
|:--|:--|:--|
| `0.0288` | HIST | §二十一·4 之前期估計值（後由 docs/11 精算） |
| `1.6435` | HIST | docs/05/§十七 歷史列 |
| `2.0975e57` | HIST | 外部答覆之量級（§二十一·3 反駁用） |
| `60.8968` | HIST | docs/05 之舊缺口（§十七 更正對象） |
| `78.4965` | HIST | docs/09 之後見對照值（§十七 已判錯，原文保留） |
| `1.44189258884e12` | EXTERNAL | docs/09 §10 更正表之歷史殘差 |
| `1.70269708` | EXTERNAL | §二十一·2 Gemini r=√44/2^43 之 N（我方 1.702697465） |
| `1.82650655` | EXTERNAL | §二十一·2 Gemini r=44/2^43 之 N（我方重算 1.826506997） |
| `48.0088` | EXTERNAL | M24 之 γ₇/γ₁（跨記錄，且屬 M24 之 μ/e） |
| `0.333333` | CROSS | 1/3 對照值 |
| `0.338951545726743` | CROSS | p 之 15 位寫法（data/06 存更長） |
| `0.338951545727` | CROSS | p 之 12 位寫法（data/06 存更長） |
| `2.2852931e-21` | CROSS | μ 之 8 位截短（跨記錄慣例寫法） |
| `2381122364445556088899098123135137176272124733.7561` | CROSS | docs/07 之巨數（data 存整數形式） |
| `246.2196` | CROSS | v_SM（跨記錄） |
| `7.8846269e60` | CROSS | N_IDCM（M6/O38 域，跨記錄） |

---

## §5 ★ 分類器修正（append-only，2026-12-01）：加自身排除，達確定性

**問題**：原版把自身三件產物計入池／掃描面 —— ① `data` 內自身 json（上輪 TRUNC 清單）② 自身 `run` log
③ 自身報告 md ⟹ **自指**：上輪清單變下輪「已申報證據」，分類數逐輪漂（實測連跑三次：TRUNC 6 → 8 → 13）。

**修法**（`scripts/17_trace_reconcile.py`）：建池／掃描時顯式排除自身三件（`data` json、`run` log、本報告 md）。

**修正後（兩跑 md5 逐字相同 ⟹ 已收斂）**：

```
TRACE 419｜RECORD-KEEP 23｜CROSS 4｜EXTERNAL 4｜HIST 2｜TRUNC 13｜DOCONLY 19
未分類 = 0（V1 PASS）
```

⟹ §2 表之數字屬**修正前**（含自指），只作歷史，**不得作漂移指標**；今後以本節為準。
