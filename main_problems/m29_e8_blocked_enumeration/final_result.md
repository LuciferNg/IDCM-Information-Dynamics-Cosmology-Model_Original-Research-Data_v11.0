# M29 final_result — E₈（V^{9→7}）3,679,075,400 態分塊全枚舉（未剪枝）

> 狀態：✅ **closed**（T1–T4 全成立）｜2026-12-03
> 腳本：`scripts/00`–`07`、`run_r2.sh`、`watch_run.sh`、`m29_kernel.py`、`e7chain_frozen.py`
> 判準：`SESSION_START §五`（跑前寫死）｜禁區：`01_problem_record §六`（不剪枝／不 float32／不改容差／不改寫舊結論）

---

## 一句話

> **3,679,075,400 態之未剪枝 `V^{9→7}` 四波通道（na=3, ncre=1）已在 float64 下以 220 塊 × 2^24 全枚舉完畢：13,597,862,678,400 = 1.359786e13 條路徑，兩跑 56.8 h／58.5 h；兩跑 digest 逐字節相同、`V97φ_4^9` 逐位相同；既有結論零變更（E₈ 相對差 1.456e−16）。**

---

## 一、判詞（T1–T4）

| # | 待證 | 結果 | 依據 |
|:--:|:--|:--:|:--|
| T1 | 全枚舉在 float64 下可行（不剪枝、外存分塊） | **✅** | runA 220/220（56.8 h）、runA2 220/220（58.5 h）；`data/03_combine_runA*.log` |
| T2 | 未剪枝身份保真（kernel 全集，不得以 0 權重跳過） | **✅** | 全 220 塊 `paths ≡ 3,696×n`，違例 `[]`；Σn = 3,679,075,400；`data/06_audit*.log` A1/A2 |
| T3 | 兩跑同碼 ⟹ stdout byte-identical、V97 bit-identical | **✅** | C5 `digest byte-identical=True｜V97 逐位相同=True`；`data/03_combine_runA_vs_runA2.log` |
| T4 | 全枚舉不改既有結論（Q1–Q3、T1–T4） | **✅** | E₈ Δrel 1.456e−16；φ 三量 2.4–4.2e−16；全 append-only |

**verdict = closed**（非 negative／falsified：本 M 為工程落地，判準為可執行性＋保真性，非物理預言）。

---

## 二、核心數字

```
NQ9   = C(52,9) = 3,679,075,400        NQ7 = C(50,7) = 99,884,400
BLK   = 2^24 = 16,777,216              ⟹ 220 塊（末塊 4,865,096）
每塊 paths = 3,696 × 2^24 = 62,008,590,336
總路徑 = 3,696 × 3,679,075,400 = 13,597,862,678,400 = 1.359786e13
acc shard = NQ7×8 + 128 = 799,075,328 B（12 片 / 跑）

‖V97φ_4^9‖ = 105.86503028921538（歷史稠密 105.8650302892153；錨 105.8650302892153）
  rel 8.054e−16｜max|Δ| 7.105e−14｜‖Δ‖/‖hist‖ 1.032e−15｜差異態 97,767,081

E₈ 控制組 −199888.18990182542｜實驗組 −199888.18990182545｜Δ −2.910e−11｜rel 1.456e−16
φ_{5,7} 25750.639539127482 → …493（4.238e−16）
φ_{6,5} 859490.01893388957 → …981（2.709e−16）
φ_{7,3} 12111024.433012757 → …761（3.076e−16）
```

---

## 三、兩跑對照

| 項目 | runA | runA2 |
|---|---|---|
| 起跑 | 2026-11-29 01:49 | 2026-12-01 10:59 |
| 完賽 | 2026-12-01 10:38 | 2026-12-03 21:27 |
| 牆鐘 | 56.8 h | 58.5 h |
| 單塊均值 | 3.06 h | 3.12 h |
| digest sha256 | `9cbf67e089c46fb2…`（220 行） | 同 —— **逐字節相同** |
| V97 | — | **逐位相同**（uint64 位型比對） |

塊時最快者兩跑皆在**末段**（runA2 塊 219 = 1,683 s）：高 rank 塊 nnz 密度低（全期 8.75%–73%），非跳源。

---

## 四、閘水位與自我批鬥

```
03_combine_compare   C1–C5   ✅ 5/5（runA vs runA2）
06_audit_independent A1–A4   ✅ 4/4（runA2；runA 亦 4/4）
04_q3_tail_compare   Q3-0/A/B ✅ 3/3（runA2；runA 亦 3/3）
```

**同輪揪出並修正之閘缺陷（不可隱）**：
1. `03` 之 `C2_stdout_digest` 原寫 `gate(..., True, …)` ＝ **恆真閘**，結構上不可能 FAIL 卻計入「4/4」。已改真斷言（220 行／n 域／`paths ≡ 3,696×n`／全 finite），改名 `C2_digest_table`。**公告句：12-03 前之「4/4」實質只得 3 條；新舊水位不可比。**
2. `03` C5 分支兩真 bug（`digest_table(tag2)` 缺 `nw`、`load_run(tag2)` 缺 `NW/NB`），係首次執行 `tag2` 路徑才暴露；C5 現額外斷言 `e2 is None`（run2 覆蓋）。
3. 修正後所有數值（sha、rel、錨差）**逐位不變** ⟹ 判詞不動。

---

## 五、方法記錄（可重用）

```
引擎      rankfast kernel（只換 combinadic rank 算法；幅度律／累加次序／剪枝政策／精度／plan 不變）
          ⟹ naive vs rankfast 逐位相同（A3 三塊各 100k 源），1.44–1.60×
分塊      BLK = 2^24 源區間；輸出（rank 區間）分塊 bit-identical，源區間分塊 ≲1 ulp
CH        50,000（掃描 50k/100k/200k ⟹ 4,952/4,529/4,317 src/s；兼限制 kill 損失）
並行      12 工人；實測 aggregate 18,768–19,212 src/s（理想 28,512 之 66–67%）
          Ryzen 5 5600X：6 物理核 × SMT2 ⟹ 線性外推 33–34 h 之預估錯誤已更正為實測制
續跑      led_w*.json（水位）＋ dig_w*.jsonl（塊 digest）＋ acc 分片；kill 零損失
禮讓      外部 session 進程只 renice 19，**永不 kill**；守衛進程自動退出
```

---

## 六、證據檔

```
docs/00_freeze.md          凍結合約（§0.1–0.2 判據、§0.5 資源、§0.6 事故註）
docs/01_r1_small_case.md   R1 5/5（V^{3↔5} 58,442,310；未剪枝 ≡ 剪枝 max|Δ| = 0）
docs/02_r2_blocked_enum.md R2 計劃、C1–C5、§2.5.1 預演、§2.6 時序
docs/03_q3_verdict.md      Q3 No change ＋ §8 閘自查
docs/04_t3_two_runs.md     T3 兩跑同碼（本檔為其摘要）
01_problem_record.md       §十（Q1–Q3）、§十一（T3）
data/03_combine_runA.log｜03_combine_runA2.log｜03_combine_runA_vs_runA2.log
data/04_q3_tail_runA.log＋json｜04_q3_tail_runA2.log＋err｜04_q3_tail_ctrlonly.json
data/06_audit_runA.log｜06_audit_runA2.log
/home/wsl/idcm_ckpt/M29/data/{runA,runA2}/（12 acc × 2 跑 ≈20 GB）｜V97_runA.npy｜V97_runA2.npy
雜湊：03_combine_runA_vs_runA2.log 5b6522ee…｜03_combine_runA2.log d3e2d155…｜
      06_audit_runA2.log 463e2ab4…｜04_q3_tail_runA2.log c2bdceb8…｜03_combine_compare.py 5c8f59dc…
```

---

## 七、殘留（不影響 closed）

```
docs/02 §2.6 之早期 ETA 估算（33–34 h）已就地附註更正，原文保留（append-only）。
runA/ 與 runA2/ 共 20 GB 置於 /home/wsl/idcm_ckpt/M29/data/（非 repo），可日後清理，非本 M 判據。
```

---

## 八、收尾同步（2026-12-03，append-only）

state: closed ｜ verdict: closed（register `close` 2026-12-03）

```
ledger：00 11/11｜01 5/5｜03 4/4（runA）｜03 4/4（runA2）｜03 5/5（vs runA2）｜
        04 3/3（runA／runA2；ctrl-only 2/2）｜05 5/5｜06 4/4（runA／runA2）
audit：A1–A10 ＋ H1–H4；判詞見 data/08_audit_verify.json（不抄數字）
json：00_reproduction_gate.json｜01_r1_small_case.json｜03_combine_runA.json｜
      03_combine_runA2.json｜03_combine_runA_vs_runA2.json｜04_q3_tail_runA.json｜
      04_q3_tail_runA2.json｜04_q3_tail_ctrlonly.json｜05_resume_gate.json｜
      06_audit_runA.json｜06_audit_runA2.json｜08_audit_verify.json
scripts：00–08 正典支 ＋ m29_kernel／e7chain_frozen（庫）＋ run_r2／watch_run（driver）＋
        oneoff/probes_m29（7 檔探針，原只存活 ckpt，已歸檔）
**γ 鏈名**：本 M 之 γ 表屬 /90 鏈（γ₁ = 0.004871899480351504、Σγ = 88），
        非 v11 正典 /88（Σγ = 90）；只用於引擎表身份核 ⟹ 零重算（docs/00 §0.7）。
```

**本輪（收尾八步）零判詞變更**：所有閘值與 2026-12-03 之 closed 判詞逐位相同。