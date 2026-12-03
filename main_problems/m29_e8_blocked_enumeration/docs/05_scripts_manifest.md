# M29 §05 腳本清冊（scripts manifest）

> 收尾八步之①：本對話全推導鏈之**每一支**腳本、其**產物 data**、其**對應文檔節**。
> 建檔：2026-12-03。凡本節未列者即屬缺口（下節 §缺口誠實聲明）。

---

## §1 L1 正典支（`scripts/[0-9][0-9]_*.py`）

| 腳本 | 用途 | 產物 data | 對應文檔節 |
|---|---|---|---|
| `00_reproduction_gate.py` | 凍結閘 G1–G7：引擎 hash、γ 表身份、態空間、220 塊覆蓋、記憶體、錨值 | `data/00_reproduction_gate.json`／`.log` | `docs/00_freeze.md` §0.1–0.5；`docs/02` §2.1 |
| `01_r1_small_case.py` | R1 小態數重驗（V^{3↔5}）：paths 58,442,310、未剪枝 ≡ 剪枝逐位 | `data/01_r1_small_case.json`／`.log`／`.r1_small.out` | `docs/01_r1_small_case.md` §1.1–1.5 |
| `02_r2_blocked_enum.py` | worker：220 塊源區間枚舉 → acc 累加（未剪枝，CH=50,000） | **runtime**：`ckpt/<tag>/acc_w*.npy`、`led_w*.json`、`dig_w*.jsonl`、`w*.err` | `docs/02` §2.2–2.6 |
| `03_combine_compare.py` | 合併 acc → `V97_<tag>.npy`；C1–C5 閘；canonical digest 表 | `data/03_combine_<tag>.json`／`.log`（＋`_vs_<tag2>`）；`ckpt/V97_<tag>.npy` | `docs/02` §2.5、`docs/03` §2、`docs/04` §2 |
| `04_q3_tail_compare.py` | Q3 尾鏈比對：E₈ 與三條 φ 投影（控制組 vs 全枚舉） | `data/04_q3_tail_<tag>.json`／`.log`；`data/04_q3_tail_ctrlonly.json` | `docs/03` §3–§4、`docs/04` §4 |
| `05_resume_gate.py` | 續跑閘 S1–S5：kill 後續跑無重無漏、digest 逐字節 | `data/05_resume_gate.json`／`.log` | `docs/02` §2.3 |
| `06_audit_independent.py` | 獨立審計 A1–A4：paths≡3,696×n、覆蓋、naive vs rankfast 逐位、digest sha | `data/06_audit_<tag>.json`／`.log` | `docs/04` §3 |
| `07_status.py` | 狀態監看（只讀，帳本優先）——**無 json**（utility） | 【doc-only】stdout | `docs/02` §2.6 |
| `08_audit_verify.py` | 自寫審計器：A1–A10 ＋ H1–H4（含本清冊本身） | `data/08_audit_verify.json`／`.log` | 本檔；`docs/06_audit_report.md` |

## §2 庫／引擎（被 import，非獨立支）

| 檔 | 角色 | 產物 | 文檔 |
|---|---|---|---|
| `m29_kernel.py` | 枚舉 kernel（rankfast／naive 兩路；幅度律、累加次序、剪枝政策） | kernel sha256 記於 `data/00_reproduction_gate.json` 之 `kernel_sha256` | `docs/00` §0.2、`docs/02` §2.2 |
| `e7chain_frozen.py` | 下游尾鏈凍結引擎（Q3 用；與 `ckpt/e8/e7chain.py` 同檔） | 由 `04` 之 `Q3-0_engine_hash` 閘核 | `docs/03` §3 |

## §3 driver／監看

| 檔 | 角色 | 產物 | 文檔 |
|---|---|---|---|
| `run_r2.sh` | 起 12 worker、寫 `PLAN.json`／`RESUME.md` | `ckpt/<tag>/PLAN.json`、`RESUME.md` | `docs/02` §2.3–2.4 |
| `watch_run.sh` | 進度監看：只在塊數變化時輸出、心跳 3600 s、220 塊即 `ALL_DONE` | 心跳 stdout（不入 data） | `docs/02` §2.6 |

## §4 探針（`scripts/oneoff/probes_m29/`，原只存活於 ckpt，2026-12-03 歸檔）

`scripts/oneoff/**` 不入 L1 glob ⟹ 不影響水位。全部為「量測／提案評估」，判據不含於其內。

| 探針 | 量度內容 | 落成支／文檔 |
|---|---|---|
| `probe_ch.py` | CH 掃描：50k／100k／200k ⟹ 4,952／4,529／4,317 src/s | 決策 CH=50,000 → `docs/02` §2.4 |
| `probe_cost.py` | 單內塊時間分解（sort／rank／`add.at`／重數） | `docs/02` §2.4（`add.at` 只佔 3.5%） |
| `probe_timing.py` | 未剪枝 vs 剪枝 (3,1) 通道吞吐（真數據、隨機 rank 窗） | `docs/02` §2.4 |
| `probe_r1_anchor.py` | R1 兩整數重現：paths 58,442,310、elements 54,532,500（後者屬另一歸約） | `docs/01` §1.2、§1.6 |
| `probe_rank_decomp.py` | 前綴／後綴 rank 分解提案（只量測） | 未採用（保留作評估記錄）→ `docs/02` §2.5 |
| `probe_kernel_insert.py` | 插入已排序 Ssur 取代 `np.sort(7)` 提案（只量測） | 未採用 → `docs/02` §2.5 |
| `renice_guard.sh` | runA2 期間 CPU 禮讓守衛：只 `renice 19`、**永不 kill**、worker 全滅即退出 | `docs/02` §2.6.2 |

**探針 → 落成支對照（heredoc 探測升為正典支者）**：

```
probe_ch.py        → scripts/02 之 CH 參數（決策已寫死於 run_r2.sh）
probe_r1_anchor.py → scripts/01（R1 錨斷言）
probe_cost/timing  → scripts/02 之成本模型（docs/02 §2.4，無獨立支）
probe_rank_decomp  → 未升格；其結論（rankfast 等價）由 scripts/06 A3 以 naive 對照機核
probe_kernel_insert→ 未升格；同上由 scripts/06 A3 覆蓋
```

## §4b 收尾用一次性腳本（`scripts/oneoff/`，不入 L1）

| 檔 | 用途 | 備註 |
|---|---|---|
| `rerun_all.sh` | 收尾重跑鏈：00→01→05→03（×3）→06（×2）→04（×2），逐支寫 `data/rerun_chain.progress` | 判據一字不改，只重生產物 |
| `fix_json_names.py` | 四件套之 json 清單補 `.json` 後綴（A3 認基名） | 冪等，每處 `assert` 命中 1 次 |

## §5 缺口誠實聲明

```
① 02 為 worker，無 data json：其產物（12 片 acc 799,075,328 B／led／digest jsonl）體積
   9.0 GB／跑，屬 runtime 大檔，按記錄紀律不入 data、不入 git；存在性由 03 C1／06 A1–A2 機核。
② 07 為只讀狀態工具，無 json（【doc-only】）。
③ 07 與 watch_run.sh 之 stdout 含即時狀態（進程數、ETA），屬 volatile ⟹ 不作 byte-identical 判據；
   本記錄之 T3 判據只建於 03 之 digest 表（無耗時欄、無進程欄）。
④ 本記錄 scripts/ 之 oneoff 只有 probes_m29（7 檔），已於 2026-12-03 由 ckpt 歸檔；
   更早之 heredoc 探測無獨立檔，其結論已升為 00／01／02／06 之閘（見 §4 對照表）。
⑤ 下游 V97_<tag>.npy（799,075,328 B）與 combine_<tag>.json 存於 ckpt；本輪起 03 另寫
   data/03_combine_<tag>.json（小檔）作可追溯家，兩者同時存在。
```