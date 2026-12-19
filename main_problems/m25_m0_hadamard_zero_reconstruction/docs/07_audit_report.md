# M25 docs/07 — audit-verify 報告（A1–A10 ＋ H1–H4 ＋ trace sweep）

**腳本**: `scripts/07_audit_verify.py`（自寫，唯讀；除自身 `data/07_audit_verify.json`／`logs/07_audit_verify.txt` 外不改檔）
**判詞（生效值）**: 見 `data/07_audit_verify.json` 之 `result_line`（本檔**不抄**審計自身計數，免每加一條判據即要改四份檔）
**日期**: 2026-11-30

---

## §1 判據表

| 碼 | 判據 | 核法 |
|:--:|:--|:--|
| **A1** | 腳本覆蓋 | `scripts/[0-9][0-9]_*.py` 每個裸名出現於 `docs/06` 清冊；`oneoff/probes_M25/*.py` 亦須列 |
| **A2** | doc→script | docs／四件套內 `scripts/NN_*.py`、`scripts/oneoff/...` 引用皆存在（**只認前綴式**，散文裸檔名不判 dangling） |
| **A3** | data→doc | 每個 `data/NN_*.json`（審計自身除外）至少被一份 doc／四件套提及 |
| **A4** | log == json | 每支有 `own_checks` 之 json，其 `logs/NN_*.txt` banner 須逐字等於 `RESULT: n/n PASS  (FAIL=0)`；且 `n_pass = n_total`、`n_fail = 0`；非審計腳本皆須有 log |
| **A5** | 引用解析 | `docs/NN_*.md`／`data/NN_*.json`／`logs/NN_*.txt` 顯式引用皆存在；簡寫 `docs/NN` 至少對應一個本地檔；**兄弟記錄之簡寫（帶 `M8`／`M30` 前綴者）不判** |
| **A6** | 四件套水位 | `244 / 244` 出現於 `final_result`／`README`／`01_problem_record`；四份皆須指向 audit 產物（`docs/07` 或 `data/07_audit_verify.json`） |
| **A7** | 舊水位豁免 | `final_result` 若載 `216 / 216`，必須同檔標明「歷史水位」 |
| **A8** | 關鍵常數 | 由定義重算 `44/176/7744/912/3208/11600` 與 `L_176 − 2`（37 位），並核對文檔字串 |
| **A9** | 宣稱 vs 機核 | 全部非審計腳本 log 之 `FAIL=0`；`docs/05` 判詞 emoji（H1 ✅／H2·H3 🔴）；`docs/03` 之 null 值須與 `data/03` 逐位一致 |
| **A10** | 跨記錄字面依賴 | M30 scripts 依賴本記錄 `final_result.md` 之 4 條字串必須仍在檔 |
| **H1** | 衛生 | `scripts/**` 無 `/tmp` 字串（審計自身除外） |
| **H2** | 衛生 | 無字面 `True` 作 `chk()` 參數（永久 PASS 洞） |
| **H3** | 衛生 | 全部 md 之 `U+FFFD` = 0 |
| **H4** | 衛生 | 每份 md 之三反引號圍欄數為偶數 |
| **T** | 數字 trace | docs／四件套之 ≥4 位小數值，mantissa 須為 `data∪logs` 數字池之子串；孤兒 = 0（allowlist 見 §3） |

## §2 實測（各支水位；穩定值）

```
scripts/00 = 44 ｜ 01 = 36 ｜ 02 = 31 ｜ 03 = 13 ｜ 04 = 17     （L1 = 141）
scripts/05 = 38（L2） ｜ 08 = 26（L2′） ｜ 06 = 39（L3）        （ledger = 244）
scripts/07 = 審計（計數見 data/07 之 result_line）
```

四件套／`docs/06` 已寫入 ledger 244；審計自身計數一律不落四件套（僅指 `result_line`）。

## §3 trace sweep 與 allowlist

掃描對象：`docs/*.md` ＋ 四件套（**排除** `docs/07` 自身）；數字池：`data/*.json` ∪ `logs/*.txt`
（**排除** `data/07` 與 `logs/07`，防自指洗白：審計自身輸出不得把文檔數字變成「可追溯」）。

allowlist（**1 條**，逐條附理由）：

```
("01_problem_record.md", "41.9936")
  —— §二 屬註冊原文（凍結，不可改寫）；該比值屬上游診斷引用。
     本記錄已於 scripts/00 P12 由定義獨立重算：M_Pl/M₀ ÷ |Z(φ)|² = 41.99357669862678（dev 2.3e−5 對 6 位引用）
```

其餘全部孤兒於收尾輪修文檔（**寫多幾位有效數字對齊 data，禁改 data 遷就**）：
`docs/03` §1 之掃描 min／argmin、§3 強制點表（x／P 取 data 位數）、§4 階梯表（x／P／dex）、
§6 A 類表（`6.050965600552329e36`／`6.606681522437851e45`）、§7 反演讀數（x* 20 位）、§8 null（`6.36352e−7`）；
`docs/05`／四件套之 null 亦同步為 `6.36352e−7`。

## §4 A5 之兩個首輪假 FAIL（已修正，記錄以免下輪重追）

```
① docs/07 未存在（首輪）：本報告檔係審計之後才落碟 ⟹ 首輪 A5 必然紅；
   固定點程序：首輪紅屬正常，落檔後重跑收斂（見 §1 判詞）。
② 兄弟記錄之 `docs` 簡寫（M8 之第 10 份）曾被誤判成本地簡寫而報斷鏈：屬跨記錄簡寫。修正 = 檢查 match 前綴 `[MO]\d+\s`
   即跳過；本地 docs 簡寫仍照判。
```

## §5 A9 之口徑（宣稱 vs 機核）

- 判詞 emoji：`docs/05 §4` 之 H1 ✅／H2 🔴／H3 🔴 與 `docs/01`–`docs/04` 逐節一致。
- null 值：`docs/03 §8` 之 `6.36352e−7` ≡ `data/03` 之 `null_hit_prob`（逐位）。
- 全部非審計腳本 log `FAIL=0`（`data/*_audit_verify.json` 自身不計入 ledger）。

## §6 A10 跨記錄字面依賴（唯讀核）

M30 之四支腳本（`01_route_transcription`／`02_route_A_operator_identity`／`13_audit_verify`／
`14_residual_attack`，皆在其自身 scripts/ 下）讀本記錄 `final_result.md`，並 assert 以下字串存在：

```
① 標度定理 M25-T5        ② 1.73 dex
③ Σ_n m_n / 90           ④ m_22/2
```

四條全部保留（本輪四件套更新全屬 append-only，未改動上述任何字串）。
**本記錄不代跑 M30 腳本**（其寫 M30 `data/`，越界）；其「重跑 N/N 全中」只可記為對方自報。

## §7 未納入（不宣稱已核）

- 兄弟記錄（M8／M30／O31…）之內部一致性與判詞：**不核、不改**（超出本主題範圍）。
- 本記錄 `docs/00` §3 凍結目標值本身之物理正確性：只核「記錄與引用一致」，不重判上游。
- 生成樹數／偽行列式之獨立第三方庫核對：已由 `scripts/05` E1（顯式矩陣行列式）覆蓋，不另立。

## §8 判詞

```
audit-verify：見 data/07_audit_verify.json 之 result_line（FAIL = 0 為綠）
A5 首輪紅屬固定點程序正常現象；落 docs/07 後重跑收斂。
```

本報告為 append-only；往後若再加判據，只在本節補「更新節」，並在 `docs/06 §6` 同步清冊。

## §9 更新節（最終 seal，2026-11-30）

```
最終 seal：scripts/07_audit_verify.py → RESULT: 34/34 PASS  (FAIL=0)   EXIT=0
ledger：00 44｜01 36｜02 31｜03 13｜04 17｜05 38｜06 39｜08 26  = 244 / 244
trace sweep：106 tokens，孤兒 0（allowlist 1 條，見 §3）
確定性：PYTHONHASHSEED = 0 與 7 之審計 log byte-identical（md5 相同）
固定點：首輪紅（docs/07 未存在）→ 落檔 → 第二輪 34/34 綠 → 第三輪同分同輸出
```

**此後凍結**：本輪 seal 之後不再 append 正文；如需再加判據，依 `docs/06 §6` 與本節補「更新節」。

## §10 追加節 —— 發還輪 re-seal（2026-12-03）

```
觸發：入站增至 5 條（新增 M8 回執、M2 發還）⟹ 回覆 2 條後 docs/08／final_result／01_problem_record／README append
重跑：scripts/07_audit_verify.py → RESULT: 34/34 PASS  (FAIL=0)   EXIT=0
trace：113 tokens（+7），孤兒 0；A5 視窗由 5 字擴至 8 字（容 "M8 `docs/18`" 式跨記錄引號寫法）
判據數不變（34）⟹ 四件套水位不需再改（ledger 244）
```

---

## §鏈標識（append-only 補充，2026-12-04；不改任何推導內容）

本檔所用 `γ_n` 一律指 **88 站環鏈**（`N = 88`，`S₈₈` 循環移位，`L = 2I − S − S⁻¹`）之譜
`γ_n = 4sin²(πn/88)`；**除數 90 = Σ_{n=1..44} γ_n**（44 模之和，非 88 模之和）。
標識用途：令「除數 90」在 corpus 層可辨其鏈，避免与其他記錄之 90 混淆。

---

## §用語更正（2026-12-04，append-only；依 corpus 正典 §0 之譜約定配對）

上文「**除數 90** = Σ_{n=1..44} γ_n」之用詞**須更正**。corpus 正典之「除數 N」係**譜約定標籤**：

```
除數 88 ↔ 88 站環鏈：γ_n = 4sin²(πn/88)，Σ_{n=1..44} γ_n = 90，γ₄₄ = 4
除數 90 ↔ Dirichlet ℓ²(Z₉₀)：γ_n = 4sin²(πn/90)，Σγ = 88
```

本記錄**全程只用 88 站環鏈**（從未使用 Dirichlet 譜）。故正確措辭係
「**分母 90 = Σ_{n=1..44} γ_n（44 模 γ 之和）**」，而**不**稱之為「除數 90」。
數值與公式（如 `M₀ = Σ_n m_n / 90`）**完全不變**；本節只更正標籤，避免被讀成 Dirichlet 約定（R1 倒置）。
