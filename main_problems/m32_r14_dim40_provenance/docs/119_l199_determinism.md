# M32 docs/119 — L198／L199 收口：canonical 確定性（耗時欄剝除）

## 一、問題（已記錄）

```
L198：78→88 支鏈全綠後，git diff 之 23 檔變動【只係耗時欄】
      （json `"seconds"`、log `｜1.5s`、`[0.1s]`）
      ⟹ 重跑 byte-identical 結構上不可能
L199：修法未施行
```

## 二、設計（不改 88 支研究腳本）

```
驗收腳本：`scripts/54`（C1–C10）｜md5 基線：`logs/_canonical_md5.txt`
原則：唔改生產端（88 支腳本），而係在鏈尾加一層【正則化】，並把時序寫入 meta
scripts/normalise_canonical.py：
  json ："seconds": <num>／"sec": <num> → 0.0（鍵保留、結構不變、JSON 合法性自檢）
  log   ：`[<num>s]` → 刪；`｜<num>s` → ｜—；行尾 ≥2 空格 + <num>s → 刪
  meta  ：被剝除之原文行 append 至 logs/_timing_meta.txt（資訊不丟）
鏈序：… 87 → normalise_canonical.py → 54（審計讀正則化後之結果）
```

## 三、驗收（設計即判準，先寫死）

```
D1 正則化冪等：連跑兩次，第二次報「需改動 0 檔」
D2 內容保真：抽檢 logs/39.log 之正則化前後 diff，差異只應為耗時欄
D3 確定性：以正則化後之 177 檔（logs/*.log ＋ data/*.json）取 md5 為基線，
           全鏈重跑一次（會重新引入耗時），鏈尾正則化後 md5sum -c 應 177/177 OK
D4 審計不變：54 之 C1–C10 全 PASS、C7 未命中 0
```

## 四、判讀

```
D3 = 177/177 OK ⟹ L199 閉合（確定性可機械檢驗）
D3 有差異 ⟹ 逐檔歸因；若屬耗時以外之非確定性（如 set 序）⟹ 另行記錄，不假裝閉合
```

## 三b、實測結果（附註，append-only）

```
首輪全鏈重跑：175/177 byte-identical；唯二差異 = logs/54.log、data/54_audit_verify.json
歸因：新增 docs/119 未同步四件套 ⟹ C5／C6 FAIL ⟹ 審計輸出改變（合理，非隨機）
同步後：連跑 54 兩次 ＋ 正則化 ⟹ md5sum -c = 177/177 OK
```

## 三c、端到端全鏈（附註）

```
全鏈 chain_fail=0；54 PASS（FAIL=0）；md5sum -c = 175/177
差異 logs/05.log、data/05_provenance_scan.json ⟹ scripts/05 係【全 repo 掃描】
  命中由 94 → 110，因其他 M 新增引用本目錄名之檔案（外部狀態變，非非確定性）
重設基線後單獨重跑 05 兩次 ⟹ 逐位相同 ⟹ 177/177 OK
⟹ 確定性斷言之條件：「同一 repo 狀態」；跨 M 變動須重設基線
```