# M50 — 八步收尾審計（R40 後）

> 審計時戳：2026-12-12T12:16Z｜備份：`~/backups/m50_audit_20261212T121615Z`（1.5 MB，含 data/logs/docs/四件套/scripts）
> 審計器：`scripts/audit_m50.py`（不匹配 `[0-9][0-9]_*.py` glob ⟹ 不污染正典計數）
> 輸出：`audit/audit_report.json`｜`audit/audit_report.txt`

---

## 判詞（一句）

**發現 1 個真 FAIL、2 個四件套硬漂移、1 個清冊缺口、1 個 README 索引缺口。**
**「435 gates 0 FAIL」係【假數】—— 真值 435 checks ＝ 434 PASS ＋ 1 FAIL。**

---

## ① 腳本歸檔

```
canon 腳本 41（scripts/NN_*.py）＋ 庫 1（scripts/m50lib.py）
data 41｜logs 41 ⟹ 逐支皆有其產物與日誌 ✓（腳本↔json↔log 三對齊）

★ 缺陷（🟡 命名衛生，非缺件）：
  01_r1_content_dof.py  → data/01_r1_content_dof.json      （stem 缺 _r1）
  02_r2_anomaly_lattice.py → data/02_r2_anomaly_lattice.json（stem 缺 _r2）
  03_r2_operator_inventory.py → data/03_r2_operator_inventory.json（同上）
  ⟹ 任何「以 stem 相等核 producer」之審計器會誤報 3 個孤兒 json（本輪審計器即如此：gate=None）
  ⟹ 處理：寫入清冊映射（`docs/79_scripts_manifest.md`）；**不改名**（改名會斷 doc 引用與審計器歷史）

★ 探針：本 session 之探針全為 `python3 -c`／heredoc（無檔案殘留）⟹ 無 oneoff 目錄需要；
  診斷性探針已升為 `scripts/audit_m50.py` 之閘（可重跑）。
```

## ② audit-verify（全量重跑）

```
scripts/audit_m50.py --compare-dir <備份>：41 支逐支以 /usr/bin/python3 重跑
結果：40 支【完全一致】（stdout 逐字相同、gate 數相同、json 逐字相同）
      1 支 FAIL（03，見 ③）
```

## ③ 數字無漂移＋下游重算

```
★★ 真漂移：03_r2_operator_inventory.py
  原 log（R2 時代）：[PASS] Z1：零扇區 token 命中 | 0 命中   （當時 scripts/ 只有 2 支）
  重跑（現況）    ：[FAIL] Z1：零扇區 token 命中 | 947 命中 （scripts/ 42 支）
  該閘之謂詞 = 「scripts/ 目錄內無禁扇區 token」，掃 88／176／44／90／φ／A₅／A5／γ_n

⟹ 記錄上之「435 gates 0 FAIL」計入了 03 之【過時 log】⟹ 假數
⟹ 真值：435 checks ＝ 434 PASS ＋ 1 FAIL

★ 處置（依鐵律）：**唔改 03、唔放寬判準**。FAIL 照原樣保留（append-only）。
  該閘之語義係【R2 時點】之全域掃描；R19 起 A₅／44／88／φ 成為【推導目標】，
  謂詞於結構上已不可再滿足 ⟹ 此 FAIL 係【關於 Z1 本身之實測發現】，非推導鏈錯誤。
```

## ④ handoff 檢查

```
register 之 kind = 'handed_off'（非 'handoff'）；M50 之事件分佈：
  registered 1｜note 1｜progress 3｜closed 34｜reopened 30｜handed_off 0
⟹ M50【零】handoff（入向、出向皆無）；無待承接項
```

## ⑤ handoff 交付

```
零交付。理由逐條（殘留全部屬 M50 自身範圍）：
  quasi-IRFP 數值（F7 阻塞）‧Q1–Q3/Q6/Q7 數值對靶‧ℍ vs M₂(ℂ) ≤1 bit‧
  Z1 裁決‧A₅ 全域唯一（PSL(2,8)/PSL(2,11) 未算）‧24↔ℤ₂ 同一性‧Σm_k=12‧內容反鎖
跨版本禁：v11 ↛ v10（故不向 O38／O124 等發還）
```

## ⑥ 交付後再審計

```
register.py check（審計前）：BLOCK-DRIFT = 2，兩條皆屬 M50：
  SESSION_START.md: block=closed register=partial
  01_problem_record.md: block=closed register=partial
⟹ 已修（registry block → state: partial／verdict: partial／flags 去掉 open-only）
register.py check（修後）：見 §七
```

## ⑦ 四件套同步

```
🔴 SESSION_START.md 【嚴重過時】：
   原文「只開不推；scripts/docs/data 全空；state=closed/verdict=negative；final_result 未建立」
   實際：42 腳本／77 docs／41 data／41 logs／435 checks／register=partial
   ⟹ 已重寫 §一（現況）、新增 §一b（判詞分層）、§二（接手起點改指 docs/61＋m50lib A0 回歸閘）、
     §三（下一個動作三路線）、§六（final_result 已建立）

🔴 registry block × 2（01_problem_record、SESSION_START）：closed/negative → partial/partial

🟡 README：`grep -c 'docs/'` = 0 ⟹ 【無 docs 索引】；已補（docs/79 清冊 + 分輪索引）

✅ 01_problem_record §十二 逐輪記錄完整（第三十九輪 = R40）
✅ docs 編號 1..77 連續、無缺號無重複
✅ final_result 已含 R36／R37／R38／R39／R40 五段正面結果
```

## ⑧ 殘留／新開放問題

```
🔴 R-a  Z1 裁決（新，機核量化）：947 命中／42 支。Z1 之字面已破；實質爭點 =
       A₅（及 44／88／φ）係【輸入】抑或【結構目標】。R21 之「裸用 14/21 命中 ⟹ 加簡單性後唯一」
       與 R24 之「未知量由一個整數變成一個結構對象」皆為【結構選擇原則】，但**從未正式裁決**
       ⟹ 須一次明文裁決（否則 M50 全鏈立於一條未記帳之假設上）
🔴 R-b  quasi-IRFP 數值：F7 禁抄 β 表 ⟹ m_t 數值測試 BLOCKED（至今零數值）
🟡 R-c  Q1–Q3／Q6／Q7 數值對靶未做（只做結構判定）
🟡 R-d  ℍ vs M₂(ℂ) 之 ≤1 bit 未消（R16 F2）
🟡 R-e  「A₅ 唯一」之全域命題未完成（PSL(2,8)(504)、PSL(2,11)(660) degree 清單未由第一性得出；Z32）
🟡 R-f  R30 之 24（=#5-cycle）與 R22 之 ℤ₂ 是否同一（亦與 R16 KO-dim 分級同一）—— 未證
🟡 R-g  Σm_k = 12 = dim gauge 僅數值相符，未證同源
🟡 R-h  內容 15/16 之來源仍依賴 R12「群由內容反鎖」（Z20 非第一性）
🟡 R-i  R39 只比較三點；V₅ 軌道空間之全域極小未算（Z30）
🟡 R-j  R40 之降秩（五重軸秩 2）成因未定；交換子假說已否證
🟡 R-k  三支早期腳本之 stem 命名不一致（影響自動 producer 核對）
⚫ R-l  435→434+1 之更正已落（本檔 §三）；README/final_result/SESSION_START 同步
```

---

## 更正記錄（append-only）

```
① 「435 gates 0 FAIL」→「435 checks ＝ 434 PASS ＋ 1 FAIL」；原因：03 之 log 為 R2 時點、已過時
② 「register drift 0」（本 session 前數輪報告所用之讀法）→ 實為 grep 行數誤讀；
   真實狀態：BLOCK-DRIFT 2（已修）、REF-MISSING 23（非 M50）
③ SESSION_START 由「只開不推」改為現況（原文保留於備份）
④ ★ 帳目二次更正（R42 後）：`logs/03_operator_inventory.txt` 一直係 R2 舊 log（21 PASS、0 FAIL），
   因腳本【不自寫 log】、每輪均為手動 redirect ⟹ 舊 log 令 PASS 總數虛高 1。
   data 與 stdout 不一致 ⟹ 依鐵律重寫該 log（現 20 PASS ＋ 1 FAIL）；
   舊檔存 `~/backups/.../logs/03_operator_inventory.PRE_R41_FIX.txt`。
   ⟹ 全記錄總數之最終真值：**460 checks ＝ 459 PASS ＋ 1 FAIL**
   ⟹ 教訓（已寫入 skill 待辦）：此記錄之 log 一律由【重跑重定向】產生，任何腳本改動後須同步重寫該支 log
```