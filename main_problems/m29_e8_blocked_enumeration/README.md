# M29 — E₈ 分塊全枚舉（只開不推）

3,679,075,400 態；float64 27.411 GiB；220 塊 × 0.125 GiB。
機制已驗（bit-identical）；本 M 只做落地。**不剪枝**。

## 狀態

state: closed ｜ verdict: closed（2026-12-03）

✅ **closed**（2026-12-03）—— T1–T4 全成立：

```
T1 全枚舉可行   ✅  runA 220/220（56.8 h）｜runA2 220/220（58.5 h）
T2 未剪枝       ✅  paths ≡ 3,696×n 逐塊；Σn = 3,679,075,400；總 1.359786e13 條
T3 兩跑同碼     ✅  digest byte-identical ＋ V97 逐位相同
T4 不改舊結論   ✅  E₈ Δrel 1.456e−16；φ 三量 2.4–4.2e−16
```

## 文件

```
final_result.md            判詞與數字典藏
01_problem_record.md       §十（Q1–Q3）、§十一（T3）
docs/00_freeze.md          凍結合約（§0.7 γ 鏈名申報）
docs/01_r1_small_case.md   R1 5/5（V^{3↔5} 58,442,310）
docs/02_r2_blocked_enum.md R2 計劃與時序
docs/03_q3_verdict.md      Q3 No change（＋§8 閘自查）
docs/04_t3_two_runs.md     T3 兩跑同碼
docs/05_scripts_manifest.md 腳本清冊（逐支 → 產物 → 文檔節）
docs/06_audit_report.md    收尾審計報告（A1–A10 ＋ H1–H4）
docs/07_ckpt_retention.md  ckpt 封存／刪除裁定（sha256 實證 ＋ manifest）
docs/08_inbound_2026_12_20.md 入向發還／回執處理（6 條；04 恢復 3/3）
```

## 水位與產物（機械核）

```
ledger：00 11/11｜01 5/5｜03 4/4（runA）｜03 4/4（runA2）｜03 5/5（vs）｜
        04 3/3（×2 ＋ ctrl-only 2/2）｜05 5/5｜06 4/4（×2）
audit：判詞見 data/08_audit_verify.json（不抄數字，防與自身計數自指）
json：00_reproduction_gate.json｜01_r1_small_case.json｜03_combine_runA.json｜
      03_combine_runA2.json｜03_combine_runA_vs_runA2.json｜04_q3_tail_runA.json｜
      04_q3_tail_runA2.json｜04_q3_tail_ctrlonly.json｜05_resume_gate.json｜
      06_audit_runA.json｜06_audit_runA2.json｜08_audit_verify.json
```

重跑：`bash scripts/run_r2.sh <tag> 12`（12 工人，CH=50000）；合併比對 `scripts/03_combine_compare.py <tag> [<tag2>]`；審計 `scripts/08_audit_verify.py`。

## ckpt 現況（2026-12-06）

```
/home/wsl/idcm_ckpt/M29/data/ ＝ V97_runA.npy（763 MiB，結果本體）＋ V97_ref.npy（763 MiB）
                              ＋ runA/dig_w*.jsonl（12，逐塊指紋）＋ runA/w*.out|err ＋ run1/
M29 現佔 1.5 GiB（原 24 GiB）｜磁碟可用 356 GB
12-06 還原後只刪中間態：acc 12 檔 8.94 GiB ＋ tail_ck 46.7 MiB（還原時 12/12 sha256 MATCH 才刪）
逐塊指紋已複本入庫：data/ckpt_witness/dig_w0..w11.jsonl（220 塊全集）
能力現況：僅 08 可跑（14/14）；03／04／06 缺上游（led json／p97C／p79f）⟹ 判詞以已入庫日誌為準
裁定全文：docs/07_ckpt_retention.md（§5 刪前 manifest｜§7 全店 A 案｜§8 還原後再清）
```
