# M50 八步審計（2026-12-12，R50 後）—— 兩輪真跑

> 觸發：調律者「先進行一次八步審計再繼續」。
> 機具：`scripts/audit_m50.py`（全量重跑 56 支 canon 腳本 ＋ 與快照逐支比對）。
> 日誌：`logs/audit_8step_run1.txt`（第一輪）｜`logs/audit_8step_run2.txt`（第二輪）。
> 快照：`~/backups/m50_audit_base_20261212T184453Z`｜`~/backups/m50_audit_base2_20261212T185042Z`。

---

## §一 結果總覽

```
第一輪  561 checks ＝ 558 PASS ＋ 3 FAIL    ← 兩支審計閘「過時」被逮
第二輪  561 checks ＝ 560 PASS ＋ 1 FAIL    ← 修正後與基線逐位相同
零推導漂移：54 支有 json 之腳本，52 支 byte-identical；2 支差異逐鍵核清
```

---

## ① 腳本歸檔

```
canon 腳本 56 支（scripts/01..56_*.py）＋ m50lib.py ＋ audit_m50.py = 58 支
逐支核 logs/<script basename>.txt ⇐ 缺 0 支（修前缺 3，見下）
逐支核 data/<stem>.json      ⇐ 54 支有；53／55 只寫 txt 轉儲 + 短名 json
★ 缺漏一（已修）：logs/ 曾有三對重複檔 —— 短 stem（01_content_dof.txt…）＋
  正典 stem（01_r1_content_dof.txt…）⟹ 水位被【重複計】49 checks（609/2 而非 560/1）。
  處置：保留正典 stem 三檔、刪短 stem 三檔（快照保留）。修後 56 檔、0 缺。
★ 缺漏二（★ R56 已清零，見 docs/114）：曾 6 個 data json 之 stem ≠ 腳本 basename：
   原名（前綴省略）：01_content_dof｜02_anomaly_lattice｜03_operator_inventory｜
                  53_question_lines｜54_question_refined｜55_a_lines（＋58_drift_audit 同類）
  ⟹ 原判「不重命名，建 ALIAS 表」——【理由保留】當時估需改 6 支輸出字串 ＋ 15 處引用，
     屬回溯污染風險。R56 實測真實規模為 9 名 ／ 6 支腳本 ／ 25 處引用，且 8 檔改名前後
     md5 逐一 IDENTICAL ⟹ 風險可受控，遂執行改名並反轉閘（58 之 L1.2）。
  ⟹ 現行規則：data 檔名一律 = scripts/<stem>.py；ALIAS 表廢止（對照表存 docs/114 §二）。
```

## ② / ⑥ audit-verify（真跑兩輪）

```
第一輪（快照 base_184453Z）：
  03_r2_operator_inventory.py   exit=1   ← 唯一永久 FAIL（Z1 自掃，R19 後結構上不可滿足）
  47_r46_number_provenance_audit.py       exit=1  ★ 新 FAIL
  49_r48_123_identity_and_176_withdrawal.py exit=1 ★ 新 FAIL
第二輪（快照 base2_185042Z，修正後）：
  TOTAL: pass=560 fail=1 checks=561 ｜ mismatch_vs_backup=['47']（原因見 ③）
  scripts exit!=0 or FAIL>0: ['03_r2_operator_inventory.py']   ← 只剩永久 FAIL
```

## ③ 數字無漂移 ＋ 下游重算

```
★ 52 支腳本之 json 與快照 byte-identical；stdout 亦逐支相符（gate_match／stdout_match 全 True）
★ 兩支 json 有差異（47、49）——逐鍵核，唔係數值漂移：
   47：僅 occurrence_lines['123'] 89 → 93
        來源 = 本輪 docs/91 §九 追加（4 處「123」）
   ⟹ 屬「審計器把自己嘅記錄當輸入」之計數污染（已知類），非推導漂移
★ 兩個新 FAIL 之真因（★ 本輪最重要一節）：
   R46 設閘時命題為「123 於 M50 文獻 0 命中 ⟹ 未識別」。
   但 R48（123 = 2⟨W⟩²）與 R50（123 = L₁₀ = Tr(T̂¹⁰)）之後，123 已【被識別】⟹
   審計域結果檔（docs/90–105、腳本 47–56）必然出現 123 ⟹ 舊閘【結構上不可能成立】。
   ⟹ 處置 = 重新謂詞化（保留原意、更新範圍），**唔係關閘**：
     · 47 D1.1 → 「推導域 docs 01–89（排除 61 總帳與四件套）123 零命中」
       修：① 域收窄至 ≤89 ② regex 排除字母（否則 "O123" 假命中）
           ③ 排除四件套（`01_problem_record.md` 被 `01_` regex 誤收）
       結果：88 檔 ⟹ 123 命中 = 0 ✓
     · 49 C1.1 → 「R46 之前之導出腳本（01–46）零 123」
       結果：58 支掃描，非審計命中 = 0 ✓
   ⟹ 修正後兩閘皆 PASS，且斷言內容與原意相同（祇係範圍跟隨記錄成長）
```

## ④ handoff 檢查

```
M50 incoming = 0（待承接 0）✓
M50 → M51 handed_off 1 筆（R45，ref=docs/89）✓ 在案
```

## ⑤ handoff 交付

```
本輪無新交接；M51 之 incoming 1 屬【M51 session 承接】（register 已記），不屬 M50 之交付義務。
```

## ⑥ 交付後再 audit ＋ 下游影響

```
★ 下游影響一：docs/91（R46 結果）§二 表之 123 行「🔴 未識別」已被 R48／R50 取代
  ⟹ 已加 §九 附註（append-only，原文不動），寫明有效範圍收窄至推導域 docs 01–89
★ 下游影響二：docs/90（R46 判準）為凍結預註冊 ⟹ 不動，由 docs/91 §九 指向
★ 下游影響三：docs/61 總帳之 123 行已於 R48 輪加註（既有），R50 行新增 L₁₀ 讀法
```

## ⑦ 四件套同步

```
README／SESSION_START／01_problem_record：scripts 58｜docs 105｜data 56｜logs 56｜561 checks 一致 ✓
★ 缺口一（已補）：final_result.md **冇水位行** ⟹ 已補「水位」節（本輪）
★ 缺口二（已改）：README 之「docs 索引（79 份…）」⟹ 實際 105 份，已更新並註明索引祇覆蓋 R1–R45
```

## ⑧ 殘留／新開放整理（審計後）

```
🔴 永久 FAIL 1：03_r2_operator_inventory.py 之 Z1 自掃（947→1360 命中；R19 後結構上不可滿足）
🟡 殘留 A：R53 之 P? 未裁 34 條（散文片段，須讀上下文）—— 已完整枚舉 data/54
🟡 殘留 B：data stem ALIAS 6 項（本檔 §① 表）
🟡 殘留 C：M51 之 incoming 1（F7／quasi-IRFP）—— 屬 M51 session
🟡 殘留 D：R50 資產表之「27 bit 原始和含重疊」，去重後相異值 12（已註）
🟡 殘留 E：`logs/` 之 audit 輪次日誌（audit_8step_run1/2）不屬 canon 支，未計入逐支水位
🔵 開放（框架層）：Q3 歸一化（O171 側，非本 M）、quasi-IRFP 數值（F7 已發還 M51）
```

## §判詞

```
八步全部真跑，兩輪審計。
本輪撈到：1 個計數污染（重複 log 檔，水位虛高 49 checks）、2 個過時審計閘（已重新謂詞化）、
2 個四件套缺口（final_result 無水位／README docs 索引 79→105）、1 個下游影響未記（docs/91 §九）、
6 個 data stem 異常（建 ALIAS，不重命名）。
【零】推導漂移：52/54 支 json byte-identical，2 支差異逐鍵核為自身計數器。
水位：561 checks ＝ 560 PASS ＋ 1 FAIL（永久 Z1）。
```

## §十 附註（R56 後補記；append-only）

```
★ §① 之 ALIAS 決定已被 R56 取代（docs/114）：實測規模 9 名／6 支腳本／25 處引用，
  且 8 檔改名前後 md5 逐一 IDENTICAL ⟹ 改名執行、ALIAS 廢止、58 之 L1.2 反轉為「stem 全對齊」。
★ 本檔上列「6 個 data stem 異常（建 ALIAS）」屬當時狀態，保留作為決策史；
  現行規則見 docs/114 §六。另：58 之輸出亦正名為 58_drift_and_link_audit（同一規則）。
```