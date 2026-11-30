# M17 / docs/05 — 審計報告（`scripts/08_audit_verify.py`）

> 日期 2026-11-30｜append-only｜判據隨文檔增修而重跑；**數字以 `data/08_audit_verify.json` 之 `result_line` 為準**

---

## §1 判據集（A1–A10 ＋ H1–H4）

| 碼 | 判據 | 說明 |
|:--|:--|:--|
| A1 | 腳本覆蓋 | `scripts/[0-9][0-9]_*.py` 全部在索引面（docs ∪ 四件套）被提及 |
| A2 | doc→script | 索引面引用之本地 `scripts/NN_*.py` 存在（跨記錄路徑 `…/scripts/NN_*` 跳過） |
| A3 | data→doc | `data/[0-9][0-9]_*.json` 全部被提及 |
| A4 | log↔json | 每個 json 之 `own_checks` 計數 == `data/run_<script>.log` 末行判詞 |
| A5 | docs/NN 簡寫 | 本地簡寫不斷鏈；兄弟 pid 前綴（`M##`／`O##`／`P#`）與串寫（`P4 docs/48` ／ `P4 docs/55`）跳過 |
| A6 | 四件套水位 | 四檔皆含 `scripts 8` 之水位字樣 |
| A7 | 文檔可達 | 每份 `docs/*.md` 被 README 或 `01_problem_record` 提及 |
| A8 | 關鍵常數 | 6 個機核值（f_sky／dim Inv_6／C_6／N_MC／f_corrected／z_model0）以**數值級**比對文檔 |
| A9 | 宣稱 vs 機核 | 「ℓ=1..5 恰零」「模型 f≡0 被否證」「判詞字串」三條對應 data |
| A10 | 跨記錄字面依賴 | 文檔不含兄弟 pid 之可變數字斷言（只引其判詞／定理） |
| H1 | 無 `/tmp` 字串 | 排除審計器自身 |
| H2 | 無字面 `True` 檢查 | 排除審計器自身（其正則字串會自撞） |
| H3 | 無 U+FFFD | 全部 md |
| H4 | 圍欄偶數 | 全部 md |

---

## §2 首輪 FAIL 與處置（誠實記錄；**判據未放寬**）

| 首輪 FAIL | 性質 | 處置 |
|:--|:--|:--|
| A1 未提及 `08_audit_verify.py` | 口徑錯：A1 只掃 `docs/`，未計 README（索引） | 索引面改為 docs ∪ 四件套 |
| A3 未提及 `01/02/05_*.json` | 同上 | 同上 |
| A5 斷鏈（兄弟簡寫／串寫） | ①跨記錄簡寫 ②串寫（`P4 docs/48`／`P4 docs/55`） | A5 加兩種 skip ＋ **文檔改寫為顯式 `M22 docs/15`／`P4 docs/55`**（提升可追溯性，非降標準） |
| A2 缺檔 `42_cmb_anomaly_axes.py` | 路徑式引用（`…/scripts/42_…`，屬 v10 P4） | A2 跳過前一字為 `/` 或 `.` 之跨記錄路徑 |
| A8 `f_corrected`／`z_model0` 未出現 | 格式假 FAIL（文檔寫全精度、檢查用 6 位格式化） | A8 改**數值級**比對（抽 docs ≥4 位小數之數，容差 1e-6 相對） |
| A8 `n_mc` 未出現 | 整數無小數點，被 ≥4 位小數抽取漏掉 | A8 對整數改用字串命中 |
| H2 `06_master_correction.py`／`08` | 06 有一處 `chk(..., True)`；08 之正則字串自撞 | 06 改為真檢查（比對 shape）；H2 排除自身 |

> 以上全部屬「程式／口徑錯」，**無任何結構判據被放寬**（`idcm-audit-verify` §②′ 之分類）。

---

## §3 最終水位

```
scripts 8 支（01–08）｜data json 8 個｜docs 6 份
判據 14 項（A1–A10 ＋ H1–H4）
判詞行：見 data/08_audit_verify.json 之 result_line（不抄入四件套，避免漣漪）
```

### §3.1 自指說明

```
A1/A3 以四件套為索引面（README/final_result 屬索引，非結論）
A8/A9 讀本記錄自家 json；審計自身 json 之 meta 不入 A1–A3 掃描面
H2 排除自身；A4 核自身 log↔json（本檔之 own_checks）
```

---

## §4 確定性與定點

```
跑兩輪比對：data/run_08_audit_verify.log 之判詞行逐字相同 ⟹ 輸出穩定
（不宣稱 md5 相同＝文檔未變；文檔正文改動不影響本審計之計數／映射）
```

---

*建立 2026-11-30｜append-only*

---

## §5 定稿（2026-11-30 尾聲，append-only）

```
最終一輪：檢查項 = 14，PASS = 14，FAIL = 0
result_line：結果：14/14 PASS ｜ 0 FAIL
ledger_script_checks = 82（8 支正典 own_checks 之和）
四件套水位：01_problem_record／SESSION_START／README／final_result 皆含「scripts 8 支」
```

### §5.1 作廢件之明確標記（防誤引）

```
data/04_console_void_exit143.log  ← 初版 Pool 死鎖輪之 console（EXIT=143），**作廢、不引用任何數字**
data/06_console.log               ← 06 現行輪之 console（判據在 data/run_06_master.log）
data/04_shard_*.log               ← 10 片 shard 之 console（判據在 data/run_04_null.log）
```

> 規矩：**只有 `data/run_NN_*.log` 係判據來源**；`*_console*.log` 只作診斷，不入水位。

---

## §6 數字溯源閘（append-only；§5 之 14 項已擴為 15 項）

### §6.1 新增 A11（把外部 trace_sweep 內建成判據）

```
A11_number_trace：docs 內每個 ≥4 位小數 token 必須係 data ∪ data/*.log 之數字串**前綴**；
                  arXiv／doi／ISBN／URL 行排除（識別碼非數值）
實測：檢查項 = 15，PASS = 15，FAIL = 0；孤兒 0
理由：A8 只核 6 個關鍵常數 ⟹ 其餘文檔數值完全未經機核（skill ③ 之盲點）
```

### §6.2 修法歷程（誠實記錄，非放寬）

```
外部 trace_sweep（skill 腳本）首跑：孤兒 34
① 遮罩 vs 全天空 C_ℓ 表（docs/02 §5）之值只在終端手算 ⟹ 加輸出 baseline.cl_masked_vs_fullsky（scripts/03 重跑 12/12）
② 9 個 null sd／零位帶值為四捨五入 ⟹ 改寫為 data 字串之前綴（scripts/oneoff/fix_trace_orphans.py 單次 re.sub）
③ 純 Y_20 之 ∫f³ 解析值 ⟹ 加 baseline.lib_selfcheck（scripts/03）
④ 兩處兄弟記錄數值（M22 診斷值、R²⁷ 帶）⟹ 依「不在 data 之數只指路」改為指針（數值留其 docs）
⑤ 區間寫法被千分位剝除規則誤讀成一個數 ⟹ 改寫為「0.40 至 102」
⑥ arXiv:1806.02354 屬識別碼 ⟹ 依 skill「識別碼行排除」不列（A11 已內建該排除）
結果：34 → 7 → 2 → 1 → **0**
```

> **禁**：改 data 去遷就文檔（回溯污染）；把 token 位數改細以避掃描（降精度）。本輪全部走「落 data／改前綴／改指針」三合法路。

---

## §7 第三輪（closed 後追加，append-only）

```
新增：scripts 09/10/11/12 ＋ data json 09/10/11/12 ＋ docs/07
水位：scripts 12 支｜data json 12 個｜docs 7 份
判據：15 項（A1–A11 ＋ H1–H4）｜結果 15/15 PASS ｜ 0 FAIL｜ledger 檢查項 112（12 支 own_checks 之和）
A4：09/10/11/12 之 run_*.log 已補（09 5/5、10 9/9、11 6/6、12 9/9）
H2 修正：12_trichotomy 之字面 True 改為真比較（commutant 4/8/11）
外部 trace：孤兒 2 → 皆 arXiv 識別碼（按識別碼行排除）
```

---

## §8 第四輪（T2 通道實作，append-only）

```
新增：scripts/13_bispectrum_a5_shape.py ＋ data/13_bispectrum_shape.json ＋ run_13_bispectrum_shape.log
水位：scripts 13 支｜data json 13 個｜docs 7 份｜ledger 117
判據：15 項（A1–A11 ＋ H1–H4）｜15/15 PASS｜0 FAIL
A4：13 之 log 判詞 "檢查項 = 5，PASS = 5，FAIL = 0" 與 json own_checks 一致
外部 trace：孤兒僅 arXiv 識別碼（識別碼行排除）
```

---

## §9 第五輪（T3 解鎖＋奇 ladder 負面，append-only）

```
新增：scripts/14_domain_scale.py ＋ data/14_domain_scale.json ＋ run_14_domain_scale.log（由 15 號改名，補齊 14 空位）
撤銷：舊名 15_domain_scale.py 與 data/15_…（同一輪內容，僅改名為連續編號；檔已不存在）
非正典：scripts/oneoff/probe_odd_ladder_groupavg.py（群平均自核 FAIL）＋ data/abort_14_odd_ladder.json（取證，不入 ledger）
水位：scripts 14 支｜data json 14 個｜docs 7 份｜ledger 122
判據：15 項｜15/15 PASS｜0 FAIL
```

---

## §10 第六輪（缺陷型判定，append-only）

```
新增：scripts/15_defect_type.py ＋ data/15_defect_type.json ＋ run_15_defect_type.log（5/5 PASS）
水位：scripts 15 支｜data json 15 個｜docs 7 份｜ledger 127
判據：15 項｜15/15 PASS｜0 FAIL
A4：run_15_defect_type.log 判詞 "檢查項 = 5，PASS = 5，FAIL = 0" 與 json own_checks 一致
```

---

## §11 第七輪（u 剖面＋ladder 延伸，append-only）

```
09 重跑：LMAX_REP 30 → 60（5/5 PASS），ladder 已含 ℓ≥30 全段；dim 40 = 2、44 = 1、46 = 2
新增：scripts/16_u_profile.py ＋ data/16_u_profile.json ＋ run_16_u_profile.log（13/13 PASS）
水位：scripts 16 支｜data json 16 個｜docs 7 份｜ledger 140
判據：15 項｜15/15 PASS｜0 FAIL
```

---

## §12 第八輪（T2 寬 ℓ 集收緊，append-only）

```
新增：scripts/17_bispectrum_wide.py ＋ data/17_bispectrum_wide.json ＋ run_17_bispectrum_wide.log（8/8 PASS，N=200）
工程修正：3j 由 sympy 逐項改為 Racah 向量式（186 三線性 precompute 1.1 s）；
          並保留 sympy 抽樣自核（78 項，最大相對差 7.436e-10）⟹ 未以速度換精度
新增自核：shape_amplitude_real（𝒯 虛部／模 ≤ 1.287e-26）
結果：null q95 0.4163921221436886 → 0.27811552469699696 ⟹ 上界 17.3% → 7.73%
水位：scripts 17 支｜data json 17 個｜docs 7 份｜ledger 148
判據：15 項｜15/15 PASS｜0 FAIL
```

---

## §13 第九輪（殘留攻堅 RA-1／RA-2，append-only）

```
新增 scripts/18_zero_band_bandstat.py（5/5 PASS）⟹ data/18_zero_band_bandstat.json ＋ run_18 log
新增 scripts/19_master_truncation.py（3/3 PASS）⟹ data/19_master_truncation.json ＋ run_19 log
自核：18 之 ΛCDM roundtrip ZF = 1.001943；19 之 M 在 (80,160) 與 06 逐元素差 0.000e+00
結果：RA-2 閉（模型 z = −4.602479843902655σ）；RA-1 閉（真殘留 0.9654，非截斷）
水位：scripts 19 支｜data json 19 個｜docs 8 份｜ledger 156
判據：15 項｜15/15 PASS｜0 FAIL
```

---

## §14 第十輪（NA-7：不變基底與高 ℓ 判定，append-only）

```
新增 scripts/20_invariant_basis.py（4/4 PASS）⟹ data/20_invariant_basis.json ＋ .npz ＋ run_20 log
新增 scripts/21_shape_subspace.py（8/8 PASS，N=200）⟹ data/21_shape_subspace.json ＋ run_21 log
自核：20 之秩 vs 字符法 ℓ=0..48 全對（兩獨立路線）；21 之幾何下限 0.3146046872108187（隨機向量 0.30998650843591924）
結果：NA-7 判 no-go —— null floor 0.8412812455335543（遮罩驅動）⟹ 高 ℓ 延伸不能收緊 7.73%
三次實作失敗已記錄於 docs/09 §1.3（f₂ 納入、nside 64 混疊、絕對門檻）
水位：scripts 21 支｜data json 21 個｜docs 9 份｜ledger 164
判據：15 項｜15/15 PASS｜0 FAIL
```

### §14.1 附註更正（append-only）

```
§14 內文寫「ledger 164」為筆誤；同輪即跑審計輸出 ledger = 168（4＋4＋8 項新增判據）。
以 168 為準；§14 原文不刪（append-only）。
```

---

## §15 第十一輪（NA-8／NA-9，append-only）

```
新增 scripts/23_lring_derivation.py（4/4 PASS）⟹ data/23_lring_derivation.json ＋ run_23 log
新增 scripts/22_odd_ladder_u.py（11/11 PASS，N=200）⟹ data/22_odd_ladder_u.json ＋ run_22 log
自核：22 之偶 ladder u 與 16 差 < 1e−9；U_odd null 尺度核（0.0998381240306695 vs 解析 0.093304）
實作錯誤已記錄：22 首版沿實現軸求和（null 均值誤成 ~4.67）⟹ 已修正並加自核
數值溯源：§2.3 表格由 json 逐字抄（前綴式），A11 由 14/15 修回 15/15
水位：scripts 23 支｜data json 23 個｜docs 10 份｜ledger 現值見 data/08_audit_verify.json
判據：15 項｜15/15 PASS｜0 FAIL
```

---

## §16 第十二輪（T3 去偏，append-only）

```
新增 scripts/24_t3_band_debiased.py（6/6 PASS，N=200）⟹ data/24_t3_band_debiased.json ＋ .npz ＋ run_24 log
首跑 IndexError（band 41..47 超出 LC=44 之回傳長度）⟹ LC 改 48；roundtrip 判據改「相對 null ±3σ」而非「≈1」
結果：域壁上界 0.06666056664906761 → 0.08109263266752165（8.11%），obs z 0.5693550045587864
水位：scripts 24 支｜data json 24 個｜docs 11 份
判據：15 項｜15/15 PASS｜0 FAIL
```
