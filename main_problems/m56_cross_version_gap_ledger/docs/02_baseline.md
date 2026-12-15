# M56 · 重現閘與基準重取（GA1）

> 執行：`scripts/01_register_snapshot.py --expect`（獨立 jsonl replay）｜`logs/01_register_snapshot.txt`
> 交叉驗證：`register.py status --version v10.0/v11.0`（sqlite 投影）——兩路數字**逐位相同**，投影一致。

## 一、重現閘結果：🔴 對唔上（SESSION_START §二 之 2026-12-14 基準已失效）

```text
              SESSION_START 基準(12-14)     實測(12-15)      Δ
v10 total              520                    533           +13
v10 registered          69                     82           +13
v11 pid                 44                     56           +12
v11 closed              23                     25            +2
v11 partial             24                     25            +1
v11 registered           1                      5            +4
v11 negative(verdict)    6                      8            +2
```

**判：停手、重取基準（SESSION_START §二 明令）。** register 於 12-14→12-15 之間新增
M54／M55 結案、M52 結案、M57–M60 立案（皆只開不推）及 M53 狀態推進 ⟹ 舊基準不可再用。

## 二、新基準（2026-12-15，先行／權威）

```text
v10.0：rows 533｜closed 220｜open 87｜partial 139｜registered 82｜retracted 4｜merged 1
       verdict：closed 229｜partial 130｜negative 19｜falsified 1｜空 154
v11.0：pid 56｜closed 25（falsified 11 ＋ negative 8 ＋ closed 6）｜partial 25｜registered 5｜merged 1
       closed 中之負面 = 19/25 = 76.0%
version 不明（雙字母 pid）：11，全部 registered
事件：6339 條｜closed 事件 333（其中 verdict=closed 150、negative/falsified 79）
問題 row：600（status 列出 600；alias 目標 merged 0）
```

## 三、兩條唔可以混用之計數（陷阱②）

```text
pid 級：v10 closed 220 ＝ 220 個主體閉合（verdict=closed 者 229，含 state 滯後項）
事件級（今日實測，kind=closed 333 條）：
   closed|closed 150 ｜ closed|negative 61 ｜ closed|falsified 18 ｜ partial|partial 104
   涉及 pid 177 個；其中 closed|closed 之 distinct pid = 97
⟹ **「193 個 closed|closed」於現行 jsonl 無對應計數**（最接近：150）。
   193 之出處與定義待核 ⟹ 列入 GL4 陳舊清單，任何文件引用 193 者一律標【待核】。
   子項事件仍會抬高事件級數字：唔可以用事件級當主問題閉合數（陷阱②）。
```

## 四、狀態滯後與空 verdict（帳務層首兩個發現）

```text
A  verdict=closed 但 state≠closed       17 項（O1/MR7 O121 O137 O173 O179 O59
                                           O222/B3 C2 G1G8 G4 G5 K1 K1b K5 N2d QV U1）
B  verdict 空                           80 項
⟹ v10 之「open 87」唔可以直接當「87 個未解問題」：其中 6 個主 pid 已 verdict=closed，
   另有 37 個主 pid 之結論自述閉合但從未登記（見 docs/05_ledger_mains.md 之 A2）。
```

## 五、附註：基準時點 vs 收口後現況

```text
· 本檔 §二 之數字係 2026-12-15 21:2x 快照（GA1 執行時刻）。
· 其後本 M 自身 close（verdict=partial）⟹ 現行 v11 為 partial 26／registered 4（pid 仍 56）。
· 引用基準時必須同時報時點；唔可以把快照當現況（陷阱③之同類錯誤）。
```
