# M29 docs/02 — R2/R3 全枚舉（220 塊外存分塊、未剪枝）

**日期**：2026-11-28 起｜**腳本**：`scripts/02_r2_blocked_enum.py`（worker）·`scripts/03_combine_compare.py`（合併）·`scripts/07_status.py`（只讀狀態）
**啟動器**：`scripts/run_r2.sh <tag> [nw]`｜**checkpoint**：`~/idcm_ckpt/m29/<tag>/`
**狀態**：🟡 執行中（見 §2.6 實測）

---

## 2.1 為何係「外存分塊」

```
上游向量 φ_4^9 = raw/(γ₁−E_9) ∈ ℝ^{C(52,9)}：3,679,075,400 × float64 = 27.411 GiB ⟹ 不可常駐 RAM
分塊：源 rank 軸切 2^24 態／塊 ⟹ 220 塊（末塊 4,865,096）；每塊串流讀 p79f 12 片（mmap）
輸出累加器 ∈ ℝ^{C(50,7)}：99,884,400 × float64 = 0.799 GiB ⟹ 可常駐（每工人一份）
```

## 2.2 算子與次序（凍結，見 `docs/00`）

```
V^{9→7} = (na=3, ncre=1) 四波通道；每源 84 移除 × 44 add = 3,696 候選，全走（W=0 亦加 +0.0）
amp = (W/90)·√(noA·(c_S+1))·φ/(fpA·mulpos)    ← 與 e7chain.op 同式（G10 逐位核）
次序：塊升序 → rm 外層 → add 值內層 → 源升序 add.at
```

兩種幅度記帳實作（`naive`／`counts` = 逐塊重數 LUT）**逐位相同**（G8：739,200,000 候選、bit=True）；
交付用 `counts`（省 252 次／塊之重數掃描）。

## 2.3 checkpoint 紀律（全部有閘為證）

```
① ledger 鍵 = 【絕對塊號】int（非工人索引）；載入時斷言「不屬本工人之塊 ⟹ SystemExit」
② acc 原子寫：np.save(x.tmp.npy) → os.replace
③ 續跑條件：acc size == NQ7*8+128（128 B = npy header）；size 不合 ⟹ 作廢重來並 WARN
④ 每塊 digest（norm/sum/nnz/acc_norm）寫 jsonl ⟹ 兩跑 byte-identical 之依據（耗時只落 stderr）
⑤ 分片／plan 覆蓋斷言：Σ(hi−lo) == NQ9（G4）；p79f 12 片逐片 size ＋ Σ == NQ9（G5）
```

續跑閘（`scripts/05_resume_gate.py`）**5/5 PASS**：

```
S1 參考跑（4 塊 × 2 工人）✅   S2 崩後 ledger 只剩 1 塊 ✅
S3 續跑補齊 ✅              S4 續跑 acc 與一次過跑【逐位相同】✅
S5 digest jsonl byte-identical ✅
```

## 2.4 合併與比對（`scripts/03_combine_compare.py`）

```
① 12 片 acc size 核 ＋ ledger 覆蓋 220 塊（無重無漏）
② V97 = Σ_{k=0..11} acc_k（固定次序）
③ canonical digest 表（按塊號排序、無耗時欄）= T3 之 stdout 產物
④ 對 p97C（歷史剪枝格、8 段、CH=2e6）：‖·‖、max|Δ|、‖Δ‖/‖hist‖、差異態數
⑤ 兩跑：digest byte-identical ＋ V97 逐位相同
```

## 2.5 判準（跑前寫死）

```
C1 覆蓋：220 塊無重無漏
C2 digest：印 sha256（T3 依據）
C3 與歷史格：相對差 < 1e−12 ⟹ 既有結論不變；否則 append-only 更正
C4 記錄錨 ‖V97φ_4^9‖ = 105.8650302892153 相對差 < 1e−12
C5 兩跑：digest byte-identical ∧ V97 bit-identical
```

### 2.5.1 預演（跑長跑前先驗管線，2026-11-29 05:5x）

```
① 03_combine_compare.py 以 gate_resume/ref（2 工人、4 塊）實跑全流程：
   C1 覆蓋 ✅、C2 digest 表 ✅（sha256 cabc7ce0…）
   C3/C4 如預期 FAIL（子集 ‖105.71‖ vs 全量 105.865，相對差 1.4e−3）⟹ 比對邏輯真係量到「未跑完」
   副產物：首 200k 源已承載 ‖105.77‖ ⟹ 全量必然落 105.8x 量級
② 04_q3_tail_compare.py 控制組（M14 正典 p97C 8 段和 → 尾鏈）：
   Q3-0 引擎 hash ✅｜Q3-A E_8 = −199888.18990182542 vs 記錄 −199888.189901825419
   相對差 0.000e+00（逐位相同）✅
⟹ 尾鏈代數／能量表／位移分母全部已驗；runA 落地後只需換 V97 並重算 V75′/V53′
```

## 2.6 執行實測（append-only，逐段補）

```
22:45:33  12 screen 啟動（w0–w3 各 19 塊、w4–w11 各 18 塊；CH=50,000）
23:50     帳本 0/220；load 13.25；12/12 進程 89% CPU
00:10     首塊未完 ⟹ 單塊 > 84 min（單核實測 4,752 src/s 之理論值 59 min；12 併發頻寬 bound 拖慢）
01:43     ⛔ run1 停止：首塊仍未完成（每工人 utime ≈9,900 s），有效 ≈1,700 src/s／工人
          ⟹ 無 acc／無 ledger 損失；log 與 PLAN 保留作證據（見 docs/00 §0.6.2）
01:49     ▶ runA 啟動（kernel=rankfast；CH=50,000；NW=12；220 塊）——調律者 A 案批准
02:11     帳本 0/220（正常）；預期首塊 ≈03:40、單跑 ≈33–34 h
04:41–04:47 ★ 首批 4 塊落地：10,307／10,389／10,563／10,658 s
          ⟹ 均值 10,479 s = 2.91 h／塊｜每工人 1,601 src/s｜12 工人 aggregate 19,212 src/s
          ⟹ 單跑 53.2 h｜19 塊工人 55.3 h｜兩跑 110.6 h
          ⚠ 修正 docs/00 §0.6.3 之「33–34 h／跑」：該數係「單核 4,752 × 12 線性外推」，
            實測只有 6 物理核 × SMT2 ⟹ 12 工人只得理想值之 67%（19,212 / 28,512）
05:18     ★ 中途核帳 v1（103 塊）：每塊 n ≡ 2^24、paths ≡ 3,696×n 違例 0；Σn=1,728,053,248
07:57     24 塊均時 10,686 s（範圍 10,230–11,249）
17:21     首 12 均值 3.02 h / 最近 12 均值 3.06 h（高 rank 塊散佈 → 輕微上移）
08:19(11-30) ★ 50% 中途核帳 v2（115 塊）：每工人 9–10 塊；部分 V97 ‖V‖=105.9890180761
          sum=204.1367351390 nnz=90,571,268（/99,884,400 = 90.7%）⟹ 剩 8.8 塊/工人、完成 ≈ 12-01 10:38
          註：部分範數 105.989 > 歷史 105.865 非矛盾 —— 範數非單調，末段塊淨貢獻可為負
12-01 10:38 ★ runA 完賽 220/220（總耗 56.8 h；每工人 18–19 塊；單塊均值 3.10 h）
10:40     03 合併 4/4 PASS：C3 ‖V97φ_4^9‖ 新=105.86503028921538 vs 歷史 105.8650302892153
          相對差 8.054e−16｜max|Δ|=7.105e−14｜‖Δ‖/‖hist‖=1.032e−15｜差異態 97,767,081
          C2 digest sha256 = 9cbf67e089c46fb2…
10:52     06 獨立審計 4/4 PASS：
          A1 每塊 paths ≡ 3,696×n 違例 0（全 220 塊）
          A2 Σn = 3,679,075,400；12 acc 全 799,075,328 B
          A3 naive vs rankfast 逐位相同（b17/b101/b203 各 100k 源）
          A4 digest sha256 重算 ≡ combine 記錄
11:04     04 Q3 尾鏈 3/3 PASS（878 s）：
          Q3-A 控制組 E₈ = −199888.18990182542 ≡ 記錄（相對差 0）
          Q3-B 實驗組 E₈ = −199888.18990182545｜Δ = −2.910e−11｜相對差 1.456e−16
          φ_{5,7}/φ_{6,5}/φ_{7,3} 相對差 4.24e−16 / 2.71e−16 / 3.08e−16
          ⟹ Q3 = No change（判詞見 docs/03_q3_verdict.md）
10:59     ▶ runA2（T3 第二跑）起跑：同 CH=50000／NW=12／M29_KERNEL=rankfast／同 plan
          （監看 watch_run.sh runA2 12；預估 ≈56.8 h ⟹ ≈12-03 20:00）
```

### 2.6.1 塊時序表（`data/block_times_runA.csv`，220 行，block,worker,t_end,sec）

```
均 11,002 s｜中位 11,148 s｜min 1,284 s（塊 219 = 4,865,096 源）｜max 13,143 s
Σ 672.4 worker-hours ÷ 12 = 56.0 h wall（實測 56.8 h ⟹ 1.4% 為塊間切換／收尾）
成本形態：塊 0–15 ≈10.5 ks；塊 48–167 ≈11.5–12.7 ks（高 rank 散佈）；塊 216–219 反降
          （3,130 / 3,843 / 3,148 / 1,284 s ⟹ 目標態收窄 ⟹ scatter cache 命中升高）
```

### 2.6.2 runA2 完賽與 T3 判定（append-only，2026-12-03）

```
12-01 10:59  ▶ runA2 起跑（12 工人）
12-02 00:11  塊 45（11,044 s）—— 早段 CPU 爭用已由禮讓守衛（只 renice 不 kill）化解
12-03 18:40  塊 213（11,344 s）｜首個工人達 19/19
12-03 21:27  ALL_DONE runA2 —— 220/220，牆鐘 58.5 h；單塊均值 3.12 h（1,683–14,078 s）
             末段塊 216–219 = 3,369 / 4,443 / 2,454 / 1,683 s（與 runA 同型：高 rank 稀疏 ⟹ 快）
12-03 21:33  scripts/03 runA runA2 → PASS 5/5：C5 digest byte-identical=True｜V97 逐位相同=True
12-03 21:43  scripts/03 runA2 → PASS 4/4（生 V97_runA2.npy＋combine_runA2.json）
12-03 21:55  scripts/06 runA2 → PASS 4/4（A1 paths 違例 []；A3 naive≡rankfast 逐位）
12-03 22:13  scripts/04 runA2 → PASS 3/3（E8 −199888.18990182545，Δrel 1.456e−16；900 s）
```

**T3 ✅ 成立**；M29 → **closed**（register `close --verdict closed`，`check` M29 drift 0）。判詞詳 `docs/04_t3_two_runs.md`、`final_result.md`。

**閘自查（同輪）**：`03` 之 `C2_stdout_digest` 曾為 `gate(..., True)` 恆真閘 ⟹ 已改真斷言（`C2_digest_table`）；C5 分支兩真 bug（缺 `NW`/`NB` 參數）亦已修。**公告：12-03 之前「4/4」含 1 恆真閘（實質 3）；新舊水位不可比，數值逐位不變。** 詳 `docs/03 §8`。
