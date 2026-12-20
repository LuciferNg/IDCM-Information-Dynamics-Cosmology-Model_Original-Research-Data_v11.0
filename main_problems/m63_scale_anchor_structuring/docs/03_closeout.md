# M63 docs/03 — 收尾審計（L1 確定性／L2 獨立／L3 文檔追溯／假綠普查）

> 執行：`scripts/03_audit_closeout.py` → `data/03_audit.json`｜canonical log：`logs/03_audit.txt`
> 水位：**16/16 PASS、0 FAIL、EXIT=0**

---

## §一 三層水位（L1／L2／L3）

```text
L1（結果 check，canonical log 現算）
  scripts/01_r1_h2_scale_vs_count.py    25/25 PASS（EXIT 0）
  scripts/02_r2_h1_anchor_ledger.py     17/17 PASS（EXIT 0）
  合計 42/42；chk 呼叫數逐支對 RESULT n（X2a／X2b）＝ 24→25、17，零死 check。

L2（另一條路獨立重算）
  ① H2 之恆等：sympy 精確（Planck 恆等 M_Pl·t_Pl ≡ ħ/c²；R ≡ ħ/(M₀t_Pl)）；數值另以 SI CODATA 2018 重算，
     與 corpus 逐位對（N_O38 dev 1.17e−25、N_IDCM dev 3.95e−26）。
  ② μ 之兩路：M₀/M_Pl（定義）vs R 之倒數（恆等）⟹ 差 = t_Pl 舍入，逐位對上（1.02101e−7）。
  ③ 帳本：列空間判定用 ℚ 精確高斯消元（自寫，非 numpy），另以兩正一反對照驗判別力。

L3（文檔↔數據↔日誌追溯）
  docs/01 之 5 個關鍵數字（N_O38／N_IDCM／μ／ω-spread／age 差）全部指回 data/01（X5a 5/5）；
  docs/02 之矩陣指紋（rank／nullity／rowspan／modulus）指回 data/02（X5b 4/4）；
  兩份 docs 皆明引自身 data／log 檔名（X5c）。
```

## §二 確定性（重跑逐位）

```text
X1：01／02 各重跑一次 ⟹ data/01_r1_h2.json md5 2771f11e367c…、data/02_r2_ledger.json md5 6afbe55cd7fe…
    與首跑逐位相同（兩支 EXIT 0/0）。
MC 使用：本記錄【零 Monte-Carlo】——全部判據皆精確（sympy／ℚ 高斯消元）或單點數值，無隨機源。
```

## §三 閘與程序誠信

```text
X3   凍結次序：docs/00 prereg mtime（1797683638）早於首跑 log（1797683684）⟹ 無後驗。
X3b  prereg 含 K1／K2／A1／A2 四判準。
X4   首跑 FAIL 歸型留檔：logs/01_run1_withfail.txt ＋ data/01 之 run1_withfail 欄。
X10  假綠普查（AST）：01／02 之 chk 條件【零】「字面 True」、【零】「or True」──
     本輪曾捉到 3 條（K9b／K13／K14）＋ 1 條（A10）並改寫成真斷言（詳 docs/01 §五-bis、docs/02 §六-bis）。
X9   對其他 M 目錄零寫入殘留（__gate_probe*／M63_* 掃描 = 0 命中）。
```

## §四 Session 讀寫閘（活體實證）

```text
thread 151051 已登記 scopes.yaml：
  roots      = m63_scale_anchor_structuring ＋ repo 根 README.md ＋ problem_register ＋ ~/backups
  read_roots = v11 ∪ v10        version = v11.0        mode = enforce
實錄 BLOCK（本 session 第一個動作即取證）：
  terminal 寫 m53_ir_cross_scale_layer/__gate_probe_m63.txt
  → ❌ session-write-gate BLOCKED WRITE … out_of_write_scope
另實錄：terminal 之 workdir 指向 repo 根亦被攔（out_of_write_scope）⟹ 一律用本記錄目錄做 workdir。
```

## §五 累計水位（收案時）

```text
scripts 3｜docs 4（00 prereg、01 H2、02 H1/H4、03 本檔）｜data 3（＋data/oneoff 3 件中間腳本快照）｜logs 4（含首跑留檔）
checks  25 ＋ 17 ＋ 16 = 58，0 FAIL；三支 EXIT 0
register：M63 → closed（verdict = negative）；handoff 1 條回 M53（封 H4）
```

## §六 R3 追加輪後之水位（2026-12-19 第二 session）

```text
scripts 4（01／02／04 生產 ＋ 03 審計）｜docs 5｜data 4｜logs 5
checks  25 ＋ 17 ＋ 15（生產）= 57，＋ 審計 17 = 74，0 FAIL；四支 EXIT 0
審計支已改【動態 glob】：scripts/[0-9][0-9]_*.py ↔ data/[0-9][0-9]_*.json 逐支 stem 對位
（紅線 23：加新腳本唔會自動掉出水位）；X10 假綠 AST 普查覆蓋全部生產腳本；新增 X11 追溯 docs/04。
```

---

*收案 ｜ 2026-12-19（R3 後更新）*
