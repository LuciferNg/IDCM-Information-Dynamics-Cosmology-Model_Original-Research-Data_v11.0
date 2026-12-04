# M29 §04 — T3 第二跑（runA2）獨立同碼驗證

> 判詞：**T3 ✅ 成立** —— `runA` 與 `runA2` 之 220 塊 digest 表**逐字節相同**，`V97φ_4^9` **逐位（bit-identical）相同**，下游 Q3 三量與 E₈ 於 1e−16 內相同。
> 建檔：2026-12-03 ｜ 狀態：closed 收尾證據

---

## §1 幾何與計劃（兩跑完全同參）

```
NQ9 = C(52,9) = 3,679,075,400        BLK = 2^24 = 16,777,216 ⟹ 220 塊（末塊 4,865,096）
未剪枝路徑 = 3,696 × 源數 ；每塊 paths = 3,696 × 2^24 = 62,008,590,336
總路徑 = 3,696 × 3,679,075,400 = 13,597,862,678,400 = 1.359786e13
參數：NW=12 工人、CH=50,000、M29_KERNEL=rankfast、float64 正典、未剪枝（kernel 全集）
```

| 項目 | runA | runA2 |
|---|---|---|
| 起跑 | 2026-11-29 01:49:24 | 2026-12-01 10:59 |
| 完賽 | 2026-12-01 10:38 | 2026-12-03 21:27 |
| 牆鐘 | 56.8 h | 58.5 h |
| 塊數 | 220/220 | 220/220 |
| 單塊均值 | 3.06 h（1,284–13,143 s） | 3.12 h（1,683–14,078 s） |
| 每工人 | 18–19 塊 | 19 塊 |

**塊時尾部加速之解釋**（免得被當成漏算）：兩跑之**最快塊都在末段**（runA2 塊 219 = 1,683 s、218 = 2,454 s；runA 最快 1,284 s 同屬末段）。高 rank 塊 nnz 密度低（全期 nnz 佔比 8.75%–73%），scatter-add 掠過之目標少 ⟹ 快 6 倍屬物理必然，**非跳源**；`06` A1 已逐塊核 `paths ≡ 3,696 × n`、A2 核 `Σn = 3,679,075,400`，無跳源空間。

---

## §2 T3 判據與結果（`03 runA runA2`，`data/03_combine_runA_vs_runA2.log`）

```
[PASS] C1_run_coverage: 12 acc 完整；220 塊無重無漏
[PASS] C2_digest_table: digest sha256=9cbf67e089c46fb2…｜220 行｜n 域=True｜paths≡3696×n=True｜全 finite=True
[PASS] C3_vs_historical_pruned: ‖V97φ_4^9‖ 新=105.86503028921538｜歷史=105.8650302892153｜相對差=8.054e-16｜max|Δ|=7.105e-14｜‖Δ‖/‖hist‖=1.032e-15｜差異態=97767081
[PASS] C4_anchor_record: 記錄錨 105.8650302892153 ⟹ 相對差 8.054e-16
[PASS] C5_two_runs_identical: digest byte-identical=True｜V97 逐位相同=True｜run2 覆蓋 220 塊=True
== PASS 5/5；FAIL 0
```

**C5 之兩項皆為真斷言**（非印值）：
- `digest byte-identical`：`tbl.encode() == tbl2.encode()`，220 行 × 8 欄全字節比對（含 `lo/hi/n/paths/norm/sum/nnz`，norm/sum 以 `%.17e` 全精度落表）；兩跑 sha256 皆 `9cbf67e089c46fb2…`。
- `V97 逐位相同`：`np.array_equal(v97.view(np.uint64), v2.view(np.uint64))`（uint64 位型比對，非容差比較）＝ **True**。
- run2 覆蓋：`load_run` 錯誤字串為 `None`，即 12 片 acc 齊、220 塊無重無漏。

⟹ **T3 原文「兩跑 stdout byte-identical；耗時只落 stderr」全數兌現**：digest 表不含耗時欄（耗時只寫 `w*.err`），故 stdout 可逐字節比對。

---

## §3 獨立審計（`06 runA2`，`data/06_audit_runA2.log`）

```
[PASS] A1_unpruned_paths: 220 塊，每塊 paths == 3,696×n；違例 []
[PASS] A2_coverage: 塊=220｜Σn=3,679,075,400 / 3,679,075,400｜acc 全 799,075,328B
[PASS] A3_cross_implementation: b17: bit=True；b101: bit=True；b203: bit=True
[PASS] A4_digest_sha: 重算 9cbf67e089c46fb2…｜combine 記錄 9cbf67e089c46fb2…
== 4/4 PASS；FAIL 0
```

`A3` 用 **naive kernel**（非 rankfast）重算 b17/b101/b203 各 100k 源，與 rankfast 累加器結果**逐位相同** ⟹ 分塊＋算法替換皆無損。

---

## §4 下游 Q3 重算（`04 runA2`，`data/04_q3_tail_runA2.log`，900 s）

```
[PASS] Q3-0_engine_hash: 凍結引擎 ≡ 產出下游快取之引擎（同一檔）
[PASS] Q3-A_control_reproduces_record: 控制組 E_8=-199888.18990182542｜記錄 -199888.18990182542｜相對差 0.000e+00
[PASS] Q3-B_no_change: 實驗組 E_8=-199888.18990182545｜Δ=-2.910e-11｜相對差=1.456e-16
== 3/3 PASS；FAIL 0
```

E₈ 實驗組值與 `runA` 之 `-199888.18990182545` **完全相同**（Δ 與 rel 亦同）⟹ 下游對 V97 之依賴亦逐跑可重現。

---

## §5 閘缺陷之同輪修正（重要，勿隱）

`03` 之 `C2_stdout_digest` 原為 `gate(..., True, …)` ＝ **恆真閘（結構上不可能 FAIL）**，見 `docs/03_q3_verdict.md §8`。本輪已改為真斷言（220 行、n 域、`paths ≡ 3,696×n`、全 finite），改名 `C2_digest_table`。

**公告句**：12-03 以前所報「4/4」含 1 條恆真閘（實質 3）；修正後 4/4 全實質。**新舊水位不可比**，但所有數值（digest sha、rel 8.054e−16、錨差）逐位不變 ⟹ 判詞不動。

另修 `03` C5 分支之兩個真 bug（本輪首次執行 `tag2` 路徑才暴露）：
```
① digest_table(tag2) 缺 nw 參數 ⟹ TypeError（已補 NW）
② load_run(tag2) 缺 NW/NB ⟹ 覆蓋判據失效（已補；C5 現同時斷言 e2 is None）
```

---

## §6 禁區遵循（`01_problem_record.md §六` 逐條）

| 禁區 | 本輪狀態 |
|---|---|
| ✗ 剪枝（V^{9→7} 必未剪枝） | 未剪枝：全 220 塊 `paths ≡ 3,696×n`，總 1.359786e13 條 |
| ✗ float32 化正典 | float64 全程；`norm/sum` 以 `%.17e` 落表 |
| ✗ 改容差／降 dps | 判據未動：C3 rel < 1e−12、C4 < 1e−12、C5 逐位相等 |
| ✗ 改寫舊結論 | 全程 append-only；§8／§十一 皆新增段，原文未動 |

---

## §7 證據檔與雜湊

```
data/03_combine_runA_vs_runA2.log   5b6522ee90226d87f7eb…   （T3 主判，5/5）
data/03_combine_runA2.log           d3e2d1553ae6a13f31de…   （runA2 單跑，4/4 → 生 V97_runA2.npy）
data/06_audit_runA2.log             463e2ab4e48e6c12ffcf…   （獨立審計 4/4）
data/04_q3_tail_runA2.log           c2bdceb89d1b245aa09d…   （Q3 重算 3/3）
scripts/03_combine_compare.py       5c8f59dcf46c5bed5a17…   （已含 C2 真閘＋C5 修復）
/home/wsl/idcm_ckpt/M29/data/V97_runA.npy     799,075,328 B (2026-12-03 21:33)
/home/wsl/idcm_ckpt/M29/data/V97_runA2.npy    799,075,328 B (2026-12-03 21:43)
```

**資源**：每跑峰值 ≈11.3 GB RAM、9.0 GB 磁碟（12 片 acc）；兩跑共存 ≈20 GB 磁碟。完賽時 `/` 240 GB free。

---

## §8 判詞

```
T1（全枚舉可行）    ✅  220/220 塊 × 2 跑；1.359786e13 條路徑；56.8 h／58.5 h
T2（未剪枝）        ✅  paths ≡ 3,696×源數（A1 逐塊，違例 0）
T3（兩跑同碼）      ✅  digest byte-identical ＋ V97 bit-identical（C5）
T4（不改舊結論）    ✅  全 append-only；Q3 重算 Δrel 1.456e−16
```

**M29 之四項判準全部成立，且無任何結論變更。**