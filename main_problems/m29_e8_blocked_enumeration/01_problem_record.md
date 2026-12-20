# M29 — E₈ 分塊全枚舉：3,679,075,400 態（R8 工程落地）

<!-- registry
pid:     M29
title:   E₈（V^{9→7}）3,679,075,400 態之分塊全枚舉 —— 未剪枝 kernel
state:   closed
verdict: closed
flags:   engineering; executed(Q1-Q4)
owner:   M29
created: 2026-11-27
updated: 2026-12-03
prereq:  M14 §四十四（S4 分塊 bit-identical 機制驗證）＋ R8（資源判死改判可行）
source:  調律者 2026-11-27「各自分派到新M另開session執行」；缺口出自 M14 docs/57 §十三 路線 Ⅳ
-->

> **狀態**: ⚪ 已註冊、未開推（只開不推）
> **定位**: 純工程 ＋ 正確性；**唔改判準，唔剪枝**。

---

## §〇 歸屬審計（fence）

| 準則 | 事實 | 裁定 |
|:--|:--|:--|
| ① 機制已驗 | 分塊 memmap 累加 vs 稠密 **bit-identical**、`max|diff| = 0.0`；`2^24` 塊 = 0.125 GiB ⟹ 220 塊 | ✅ 機制唔需重證，只需在目標格落地 |
| ② 硬規 | 「**不剪枝**」：`V^{9→7}` 必用未剪枝 kernel | ✅ 寫入禁區 |
| ③ 環境 | GTX 1060 3 GB；54 GB RAM；12 核；float64 27.411 GiB（29.43 GB） | ⚠️ 須分塊外存 |

**裁定**：開 M29。

---

## §一 問題陳述

| # | 問題 | 為何必要 |
|:-:|:--|:--|
| Q1 | 3,679,075,400 態之未剪枝 kernel 可否在 float32 13.706 GiB／float64 27.411 GiB 下全枚舉？ | R8 兩格 blocked 之解 |
| Q2 | 分塊（220 × 0.125 GiB）與稠密是否 bit-identical（目標格重驗）？ | 正確性閘 |
| Q3 | 全枚舉結果是否改變 `V^{9→7}` 之既有結論？ | 否則只係工程收據 |

---

## §二 待證命題（🔴 未證；判準跑前寫死）

| # | 待證 | 失敗判準 |
|:-:|:--|:--|
| T1 | 目標格分塊 ≡ 稠密（bit-identical，`max|diff| = 0`） | 任何非零差 ⟹ 🔴 |
| T2 | 未剪枝（kernel 全集；不得以 0 權重跳過） | 剪枝 ⟹ 整輪作廢 |
| T3 | 兩跑 stdout byte-identical；耗時只落 stderr | 違 ⟹ 作廢 |
| T4 | 結果若改變舊結論，須以 append-only 附註記錄 | 改寫舊文 ⟹ 作廢 |

---

## §三 已知前置（附出處）

| 項 | 值 | 出處 |
|:--|:--|:--|
| 態數 | 3,679,075,400 | M14 §四十四 |
| 記憶體 | float32 13.706 GiB／float64 27.411 GiB（29.43 GB） | M14 §四十四 |
| 分塊 | `2^24` = 0.125 GiB ⟹ 220 塊 | M14 §四十四 |
| 機制 | 分塊 vs 稠密 bit-identical；`max|diff| 0.0` | M14 §四十四 |

---

## §四 開放項（P）

| # | 項 | 狀態 |
|:-:|:--|:-:|
| P1 | 目標格 bit-identical（T1） | 🔴 |
| P2 | 全枚舉（T2–T3） | 🔴 |
| P3 | 與舊結論比對（T4） | 🔴 |

---

## §五 攻擊路線（未執行）

| # | 路線 | 成本 |
|:-:|:--|:-:|
| R1 | 先在小態數（如 `V^{3↔5}` 58,442,310）重驗 bit-identical | 低 |
| R2 | 目標格分塊落地（220 塊、checkpoint 續跑） | 高 |
| R3 | 全枚舉 ＋ 兩跑 byte-identical | 高 |

---

## §六 禁區

```
✗ 剪枝（V^{9→7} 必未剪枝）
✗ float32 化正典（float64 正典；float32 只作對照）
✗ 改容差／降 dps
✗ 改寫舊結論（append-only 附註）
```

---

## §七 驗證標準

bit-identical／未剪枝／兩跑同碼／耗時落 stderr。

---

## §八 狀態

```
state = registered（只開不推）｜verdict = -｜scripts 0｜docs 0｜data 0
```

---

## §九 相關文件

- M14 `docs/49` §四十四（S4 分塊驗證）
- M14 `scripts/oneoff/probes_m14/probe_s4_chunk_validate.py`

---

## §十 執行結果（append-only，2026-12-01）

**Q1 ✅ 可全枚舉**：`runA` 220/220 塊完賽（2026-11-29 01:49 → 12-01 10:38，總耗 **56.8 h**；12 工人 × 18–19 塊；單塊均值 3.10 h，範圍 10,230–12,661 s）。未剪枝路徑 **13,597,862,678,400 = 1.359786e13** 條（每塊 `3,696 × 2^24 = 62,008,590,336`）。

**Q2 🟡 機制過、計劃 1 ulp**：
- 輸出分塊（rank 區間）**bit-identical**：R1-D 1,000 源 × 8 塊 `max|Δ| = 0`（T1 機制層 ✅）
- 220 塊（源區間）與歷史稠密：`‖V97φ_4^9‖` 新 105.86503028921538 vs 105.8650302892153，**相對差 8.054e−16、max|Δ| 7.105e−14、‖Δ‖/‖hist‖ 1.032e−15** ⟹ 1 ulp 級，**非逐位**（累加次序不同所致；此不對稱跑前已記於 `docs/00 §0.5`、`docs/01 §1.6`）
- 未剪枝身份：全 220 塊 `paths ≡ 3,696×n`，違例 0（T2 ✅）

**Q3 ✅ No change**：尾鏈 `E₈` 控制組 −199888.18990182542 vs 實驗組 −199888.18990182545，**Δ = −2.910e−11、相對差 1.456e−16**；`φ_{5,7}`／`φ_{6,5}`／`φ_{7,3}` 相對差 4.24e−16／2.71e−16／3.08e−16。全枚舉**冇**揭出任何被剪枝隱藏之貢獻（與 R1-E「未剪枝 ≡ 剪枝 逐位相同」一致）。

**待辦（T3）**：第二跑 `runA2`（同 `CH=50000`／`NW=12`／`M29_KERNEL=rankfast`／同 plan）已於 2026-12-01 10:59 起跑，完賽後以 C5 比 digest（byte-identical）＋V97（bit-identical）。

證據檔：`docs/03_q3_verdict.md`（判詞）、`data/03_combine_runA.log`（4/4）、`data/06_audit_runA.log`（4/4）、`data/04_q3_tail_runA.log`＋`.json`（3/3）、`docs/02 §2.6`（時序）。

---

## §十一 T3 完成（append-only，2026-12-03）

**runA2 完賽**：2026-12-01 10:59 → 2026-12-03 21:27（**58.5 h**），220/220 塊，12 工人各 19 塊；單塊均值 3.12 h（1,683–14,078 s）。末段塊（216–219）1.7–4.4 ks 係高 rank 塊 nnz 密度低所致（全期 nnz 8.75%–73%），非跳源 —— `06` A1/A2 已機械核。

**T3 ✅ 成立**（`data/03_combine_runA_vs_runA2.log`）：
```
[PASS] C1 12 acc / 220 塊無重無漏
[PASS] C2 digest sha 9cbf67e0…（220 行；n 域、paths≡3,696×n、全 finite）
[PASS] C3 ‖V97φ_4^9‖=105.86503028921538（rel 8.054e−16 vs 歷史；max|Δ| 7.105e−14；差異態 97,767,081）
[PASS] C4 錨 105.8650302892153 ⟹ rel 8.054e−16
[PASS] C5 digest byte-identical=True｜V97 逐位相同=True｜run2 覆蓋 220 塊=True
== 5/5
```

**獨立審計 runA2 ✅ 4/4**（`data/06_audit_runA2.log`）：A1 paths 違例 `[]`、A2 Σn = 3,679,075,400 且 12 acc 全 799,075,328 B、A3 naive vs rankfast b17/b101/b203 逐位 `True`、A4 重算 sha ≡ combine 記錄。

**Q3 重算 runA2 ✅ 3/3**（`data/04_q3_tail_runA2.log`，900 s）：控制組 −199888.18990182542（rel 0.000e+00）、實驗組 **−199888.18990182545**、Δ −2.910e−11、rel 1.456e−16 —— 與 runA 下游值**完全相同**。

**同輪閘修正（誠實記錄）**：`03` C2 原為 `gate(..., True)` 恆真閘（不可能 FAIL），已改真斷言並改名 `C2_digest_table`；C5 分支補 `digest_table(tag2, NW)`／`load_run(tag2, NW, NB)` 兩真 bug。詳 `docs/03 §8` 及 `docs/04 §5`。**新舊水位不可比**（舊「4/4」實質 3），但所有數值逐位不變 ⟹ 判詞不動。

**判詞**：T1 ✅／T2 ✅／T3 ✅／T4 ✅ ⟹ **M29 closed**。詳 `docs/04_t3_two_runs.md`、`final_result.md`。

---

## §十二 收尾八步（append-only，2026-12-03）

```
state: closed ｜ verdict: closed
ledger：00 11/11｜01 5/5｜03 4/4（runA）｜03 4/4（runA2）｜03 5/5（vs runA2）｜
        04 3/3（runA／runA2；ctrl-only 2/2）｜05 5/5｜06 4/4（runA／runA2）
audit：A1–A10 ＋ H1–H4；判詞見 data/08_audit_verify.json（不抄數字，防自指）
json：00_reproduction_gate.json｜01_r1_small_case.json｜03_combine_runA.json｜
      03_combine_runA2.json｜03_combine_runA_vs_runA2.json｜04_q3_tail_runA.json｜
      04_q3_tail_runA2.json｜04_q3_tail_ctrlonly.json｜05_resume_gate.json｜
      06_audit_runA.json｜06_audit_runA2.json｜08_audit_verify.json
```

① 腳本清冊：`docs/05_scripts_manifest.md`（逐支 → 產物 → 文檔節；含 `oneoff/probes_m29` 7 檔探針歸檔與「探針 → 落成支」對照）。
② 審計：`scripts/08_audit_verify.py`（自寫，A1–A10 ＋ H1–H4），報告 `docs/06_audit_report.md`。
③ 數字無漂移：A8 逐 token 溯源（文檔 ≥6dp 值 vs data 池，半 ulp 判據）＋ A9 宣稱 vs 機核。
④ 入向 handoff：`status --pid M29` ⟹ **待承接 0**；另有一條 M31 `note`（2026-11-28，γ 鏈名，informational）→ 已於 `docs/00 §0.7` 申報並寫成判據 `A10`。
⑤ 出向 handoff：M14（R8 措辭過時）／M31（γ 鏈名已申報回執）；詳下表。
⑥ 下游影響：本輪**零重算**（所有閘值與 12-03 closed 判詞逐位相同）；下游僅措辭級更新，已 register 發還。
⑦ 四件套：本檔（§十二）＋`README`／`final_result` §八／`SESSION_START` §六 同步；未建 `problem_start.md`（本系列對應檔 = `01_problem_record.md`，依 skill）。
⑧ 殘留：見 `docs/06_audit_report.md` §殘留。

### 12.1 Handoff 賬目（2026-12-03 23:31）

| 方向 | 對象 | 內容 | ref |
|---|---|---|---|
| 出 | M14 | 其 `docs` 第 57 份 §十三「R8 → M29（…落地未做）」措辭過時 ⟹ 請 append-only 改「已落地（M29 closed）」；本 M 未改其檔 | `docs/04_t3_two_runs.md` |
| 出 | M31 | 回執：其 2026-11-28 γ 鏈名 note 已處理（`docs/00 §0.7` 申報 ＋ 判據 `A10`）⟹ 零重算、零下游影響 | `docs/00_freeze.md` |
| 入 | — | `status --pid M29` = 待承接 0；唯一 inbound 為 M31 之 `note`（informational，不建立待辦），已如上處理 | — |

### 12.2 ckpt 封存裁定（2026-12-04，見 `docs/07_ckpt_retention.md`）

```
觸發：/home/wsl/idcm_ckpt/M29/data 佔 24 GiB，問「npy 封存抑或刪除」。
★ 刪前 sha256 全掃（35 檔）：runA/acc_w0..w11 ≡ runA2/acc_w0..w11（12/12 逐檔相同）、
  V97_runA ≡ V97_runA2、tail_ck t75 兩跑相同、gate_resume ref ≡ res
  ⟹ T3 由「digest 逐字節相同」升級為「中間態 12 個累加向量亦逐位元相同」。
裁定：刪冗餘（runA2/、V97_runA2.npy、gate_resume/、smoke/run/、tail_ck/）＝ 13.55 GiB，零資訊損失；
  保留 runA/（56.8 h 原始）＋ V97_runA.npy ＋ V97_ref.npy ＋ 探針／排程（≈10.6 GiB）。
  24 GiB ⟹ 11 GiB；磁碟可用 239 ⟹ 253 GB。
代價：`03` 兩跑模式（C5）不再可跑 —— 但重跑只重得同一份 byte（sha 已證）⟹ 無新資訊；
  證據在 data/03_combine_runA_vs_runA2.log（已入庫 424 KB）。
已驗：刪後 03／06／04 三支對 runA 重跑全 PASS（04 為冷啟 921 s，並自動重建 tail_ck 46 MiB），
  V97_runA.npy sha256 不變（325fbdd57d33af18…）；08 審計仍 14/14。
```

### 12.3 第二次裁定（2026-12-05）：全店 A 案後之追加清理

```
背景：外部 session 對整個 idcm_ckpt 執行 A 案（刪 161 檔／13.66 GiB，還原來源 /mnt/e 備份），
  並重構為 M29/data/ 佈局。§12.2 之「保留 runA/ 12 acc」已被取代。
本輪：
  ① 提取：runA/dig_w*.jsonl 12 檔（52 KB，220 塊逐塊指紋）→ repo data/ckpt_witness/
  ② 刪 V97_ref.npy（763 MiB）：讀者圖實掃 = 0（03／04 之 hist 皆由 p97C 8 片累加）；
     sha a16465c087f40d19… 已留證（docs/07 §5 manifest）
  ③ 保留 V97_runA.npy（763 MiB）：唯一讀者 04，且 acc 已無 ⟹ 重建 = 56.8 h ⟹ 屬結果本體
現況：M29 = 763 MiB（原 24 GiB）｜磁碟可用 357 GB
能力損失（誠實記）：03 C1／C5、06 A1–A3 不可再機跑；判詞不變（12-03 真跑已入庫）
已驗：刪後 04 runA 3/3 PASS（讀 V97_runA ＋ p97C 8 片）
```

### 12.4 12-05 全店 A 案之連帶影響（append-only）

```
① 誤刪與還原：本 session 曾判 V97_ref.npy「無讀者」而刪（763 MiB），
   惟全店 A 案已明示保留該檔（「保留 3 檔」之一）⟹ 已即時由 /mnt/e 還原，
   sha256 a16465c087f40d19… 與 docs/07 §5 manifest 逐位相符。
   教訓：刪「快取」前必先核上游仍在；本案腳本讀 p97C，而 p97C 同日已被刪 ⟹ 讀者圖失效。

② 斷源：全店 A 案刪 p97B／p97C／p97D 各 8 片（RETENTION.md §3.1 原列 KEEP）⟹
   scripts/04 Q3-A 控制組（E₈ 復現）不可跑（實測 FileNotFoundError p97C_0.npy）；
   03 整支亦不可跑（acc ＋ p97C 兩者皆失）。判詞不變（12-03 真跑日誌已入庫）。
   p97C 屬 M14 域 ⟹ 已 register handoff 發還，本 M 不擅自還原 6 GiB。

③ 現況：M29/data = V97_runA.npy ＋ V97_ref.npy（各 799,075,328 B）＋ dig_w*.jsonl 12 ＋ run1/
   ＝ 1.5 GiB；磁碟可用 355 GB。逐塊指紋另存 repo data/ckpt_witness/（52 KB）。
```

### 12.5 12-06 還原後再清（調律者指示：只刪中間態）

```
還原：M29/data/runA/acc_w0..w11 ＋ tail_ck 由 /mnt/e 回。逐檔 sha256 對 §5 manifest：12/12 MATCH
      ⟹ 位元忠實還原（故其後刪除＝刪副本，非毀證）
刪：acc_w*.npy 12 檔 8.94 GiB（中間態，結果已凝結為 V97_runA）＋ tail_ck 3 檔 46.7 MiB（純快取）
留：V97_runA.npy（結果本體，04 讀）＋ V97_ref.npy（店主保留、非 hist 替代）＋ dig_w*.jsonl 12 ＋ w.out/err
M29：11 GiB ⟹ 1.5 GiB｜磁碟 356 GB 可用
還原缺口（實測）：runA 無 led_w*.json（03 斷）；M14/data/e8 無 p79f／p97C（04、06 斷）
能力：僅 08 可跑（14/14）；判詞以已入庫之日誌為準；恢復需還原約 33 GiB（見 docs/07 §8.3）
```

## §十三 入向發還／回執（2026-12-20，append-only）

```
incoming 6 條（待承接 5）已全數處置，詳 docs/08_inbound_2026_12_20.md：
  M31 ×2（γ 鏈名請求／重複投遞自認）⟹ 合併回執（已於 12-03 完成，判據 A10）
  M14 ×2（R8 回執／p97C ①還原已執行）⟹ 回執；並回報 04 次斷點（e7ckpt2）與修法
  M35 ×2（RB 發還／16 日催收）⟹ RB 即本 M 12-03 之交付（closed），非待承接
零判詞變更。另恢復 04 可跑性：p97C（M14 還原）＋ e7ckpt2（本輪還原 53 檔 7.1 GiB）
  ＋ ghost path 修復 ⟹ 04 runA 3/3 PASS（1170 s）；E₈ −199888.18990182545、rel 1.456e-16
反證一條：V97_ref ≠ Σp97C（norm 105.71435001649563 vs 105.8650302892153；nnz 5,674,022 vs 99,884,400）
  ⟹ V97_ref 係稀疏（剪枝）參考，非 p97C 預合併副本
```

## §十四 第二批入向（2026-12-20T23:38 M14）＋ 00 復活（append-only）

```
入向 7 條中最後 1 條（M29 待承接 1 → 0）：M14 五點回覆，詳 docs/08 §6。
  ① V97_ref 更正雙方一致（差 ~4e-12 屬累加次序），其 §53.3(b) 措辭作廢
  ② p79f 12 檔 27.41 GiB 已還原（sha 12/12 MATCH）⟹ 00 就地重跑 11/11 PASS（193.4 s）
  ③ 判準沿用：gate 唯一輸入⟹留；純中間乘積⟹刪（M29 自家重裁見 docs/08 §6.1）
  ④ 我方未經 handoff 即還原其 e7ckpt2 —— 程序錯在我，此後先發 handoff 再動他人 data/
零判詞變更。ghost path 修復兩處（m29_kernel／00 之 p79_w*.json → M14/results/e8），備份 pre_1221
仍不可跑：03（缺 led_w*.json）、06（缺 acc）　現行可跑：00（11/11）｜04（3/3）｜08（14/14）
```
