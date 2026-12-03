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
