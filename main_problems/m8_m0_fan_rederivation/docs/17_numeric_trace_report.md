# M8 docs/17 — 文檔數字追溯分類報告（③ 步）

> 產生：`scripts/17_trace_reconcile.py --emit-report`｜分類總數 418

## §1 分類統計

| 類 | 數 |
|:--|--:|
| `TRACE` | 346 |
| `RECORD-KEEP` | 25 |
| `DOCONLY` | 18 |
| `TRUNC` | 11 |
| `CROSS` | 7 |
| `EXTERNAL` | 7 |
| `HIST` | 4 |

## §2 TRUNC（文檔截短；可升精度修正）

| 檔 | 文檔 token | 來源 data |
|:--|:--|:--|
| `01_problem_record.md` | `1.6435` | .console_04.log：1.643452676 |
| `01_problem_record.md` | `0.000412` | 18_ekchain_convention.json：0.000411561 |
| `README.md` | `1.6435` | .console_04.log：1.643452676 |
| `05_r3prime_r4prime_audit.md` | `1.6435` | .console_04.log：1.643452676 |
| `17_numeric_trace_report.md` | `4.060247045` | 18_ekchain_convention.json：4.0602470447590907715 |
| `17_numeric_trace_report.md` | `0.000412` | 18_ekchain_convention.json：0.000411561 |
| `17_numeric_trace_report.md` | `6.4170065086e9` | 18_ekchain_convention.json：6417006508.5661191844 |
| `17_numeric_trace_report.md` | `1.6435` | .console_04.log：1.643452676 |
| `18_ekchain_convention.md` | `4.060247045` | 18_ekchain_convention.json：4.0602470447590907715 |
| `18_ekchain_convention.md` | `0.000412` | 18_ekchain_convention.json：0.000411561 |
| `18_ekchain_convention.md` | `6.4170065086e9` | 18_ekchain_convention.json：6417006508.5661191844 |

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

## §4 ★ 自指說明（append-only，2026-11-30）

本報告由 `scripts/17_trace_reconcile.py --emit-report` 生成。**首跑（未生成本檔前）**之分類為：

```
TRACE 246｜TRUNC 47｜RECORD-KEEP 28｜DOCONLY 21｜HIST 8｜CROSS 5｜EXTERNAL 4   （未分類 = 0）
```

生成本檔後再跑，`TRUNC` 由 **47→11**、`TRACE` 升 —— 因本檔 §2 表把 TRUNC token **逐字列出**，
而 `data/17_trace_reconcile.json` 亦保存同一批 token ⟹ 次輪掃描把它們視為「已在 data」。
⟹ **判讀規則**：以**首跑**之 47／80 為真實分類量；次輪數字含自指，**不得作漂移指標**。

**處理結論**：`TRUNC` 類屬「文檔用較少位數書寫同一 data 值」（**非漂移**：四捨五入而非矛盾）；
四件套屬 append-only ⟹ **原文不改**，只在分類表列出來源，供日後引用時追溯。
