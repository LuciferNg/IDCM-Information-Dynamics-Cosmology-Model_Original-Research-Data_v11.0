# M56 — SESSION_START（接手起點）

<!-- registry
pid:     M56
title:   跨版本缺口整合與求解編排（v10 P/O ↔ v11 M 單一帳）
state:   partial
verdict: partial
flags:   integration; ledger; four-state-gap; stale-bound; resistance-index; read-only-cross-version
owner:   M56
created: 2026-12-14
updated: 2026-12-15
prereq:  v10 register（520）｜v11 register（48）｜M54｜M55｜P1–P15／O-collection 唯讀
source:  調律者 2026-12-14「另開一個新M用來整合求解」
-->

> **狀態**：🟡 已註冊、**只開不推**。零對賬執行、零 scripts、零 docs/數據。

---

## §一 接手起點

### 0. 定位（唔可以偏）

```text
本 M 唔係研究記錄，係【帳房】。
佢唔出新物理，只回答四條：
  邊個缺口屬邊個 ⟶ 屬邊一態 ⟶ 幾時可做 ⟶ 次序為何。
任何「我喺 M56 推出 X」= 越界，即刻搬返原記錄。
```

### 1. 六份必讀（按此序）

```text
① problem_register/register.jsonl 全量 pid×state×verdict（權威；唔好靠 README）
② v11 README §狀態快照 + M 表（只作索引，register 為準）
③ v10 README + main_problems/p1..p15 各自 final_result.md
④ M54 SESSION_START（抗性判別：有／無 forcer）
⑤ M55 01_problem_record §四（率層五個待證）
⑥ 本檔 01_problem_record §三（G1–G6 實查事實，全部附方式與日期）
```

### 2. 本 session 實際交付

```text
🟡 只開檔：01_problem_record.md（含 G1–G6 實查快照）+ SESSION_START.md + README.md + 空目錄。
❌ 唔准開 ledger 執行、唔准生成任何統計表。
```

---

## §二 重現閘（承接 session 第一件事）

```text
scripts/01_register_snapshot.py —— 期望（2026-12-14 基準）：
  v10: total 520｜closed 220｜open 87｜partial 139｜registered 69｜retracted 4
  v11: 44 pid｜closed 23（falsified 11＋negative 6＋closed 6）｜partial 24｜merged 1｜registered 1
任何一個數字對唔上 ⟹ 停手：register 已變，先重取基準再講。
零 import；用 /usr/bin/python3 直接讀 jsonl。
```

---

## §三 禁區（八條）

```text
① 禁在本 M 推他 M／他 O 之內容（本 M 只對賬、分類、編排）
② 禁改任何他記錄任何檔；跨記錄只經 register handoff／note
③ 禁四態互混：結構缺口／BC／等數據／已死 —— 每項只可一態，且必附判據
④ 禁喺 v10 任何檔引用 v11（未來函數硬閘；`register.py read-gate` 會攔）
⑤ 禁跨版本比較而未核歸一化（同符號跨版本可能不同義）
⑥ 禁把「數據已到」寫成「已解決」（到咗只係閘開）
⑦ 禁把 by-construction 不可滿足（G6）歸類為「等數據」—— 佢係結構死結
⑧ 禁改凍結預註冊（docs/58 等）；要改只能「另立新預註冊」並明標非放寬
```

---

## §四 九項陷阱（帳房特有）

```text
① register `status` 只印尾幾行 ⟹ 一定要讀 jsonl 全量，唔可以靠 status 抽樣。
② v10 有 193 個 `closed|closed` 係**子 O 級**事件，唔等於 193 個主問題閉合 —
   計數前先分清「pid 級」與「事件級」。
③ `SESSION_START.md` 係註冊時刻嘅認知，**唔可以**用嚟判當前狀態（會大幅高估開放數）。
④ README 行亦會滯後（v11 表現時缺 M51–M53 三行）⟹ 索引只可作導航。
⑤ 「等數據」項一旦儀器已死（G5），繼續等 = 永久黑洞；必須改標並 register。
⑥ 凍結預註冊嘅觸發條件可能**不可滿足**（G6）；呢個唔係「未到」，係「判準本身錯」。
   處置只能「另立新預註冊」—— 唔可以事後放寬舊判準（後驗污染）。
⑦ 「數據已到」≠「可判」：例如 0νββ 靈敏度差 IDCM 帶 1–2 個量級 ⟹ 到了都判唔到，
   屬【等數據（未達精度）】而唔係【等數據（未出）】—— 兩者要分欄。
⑧ 抗性指標 R 嘅分子分母唔可以跨版本混算：v10 之「外部可殺預言」與 v11 之「內生 no-go」
   係兩套語義，混算會得出無意義比值。
⑨ 本 M 一旦開始編排，就會有「順手推一下」嘅引力。每一次都要問：呢句屬邊個記錄？
```

---

## §五 交接 / 依賴

```text
上游（唯讀）：v10 register＋p1..p15＋o*；v11 register＋m1..m53
同輪新開   ：M54（抗性判別）、M55（tick 成本率層）—— 兩者結論必須喺 ledger 反映
下游       ：本 ledger 係「資源分配」之唯一依據；三件優先事項由本 M 出，唔由各 M 自薦
邊界       ：本 M 判「唔可做」唔等於「已否證」；否證權永遠在原記錄
```

---

## §六 承接 session 記錄（2026-12-15；append-only）

```text
§二 重現閘：🔴 對唔上 7 項（v10 total 520→533、registered 69→82；
            v11 pid 44→56、closed 23→25、partial 24→25、registered 1→5、negative 6→8）
⟹ 按閘令停手、重取基準（docs/02_baseline.md）。新基準：
   v10 533（closed 220／open 87／partial 139／registered 82／retracted 4／merged 1）
   v11 56（closed 25＝falsified 11＋negative 8＋closed 6／partial 25／registered 5／merged 1）

已交付：GL1–GL6 全部執行（docs/04–09）｜scripts 01,02,03,05,06,07,08,09,10
       收口審計 38/38 PASS｜docs/05_ledger_mains.md 為生成表（主 132 ＋ 子 94）
判：partial —— 主 pid 132 之四態已定（S51/D7/B3/X17＋帳務 A6/A2-37＋U11），
   11 項無法由登記面判態（GN1）、53 項置信中／低須原文覆核（GN2）。
```
