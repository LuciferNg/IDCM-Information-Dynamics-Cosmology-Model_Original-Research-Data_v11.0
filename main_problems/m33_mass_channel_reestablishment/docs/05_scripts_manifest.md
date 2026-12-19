# M33 / docs/05 — 腳本清冊（scripts manifest）

**日期**：2026-11-30｜**用途**：A1（腳本覆蓋）與 A3（data→文檔）之權威清單
**約定**：所有腳本一律放 `scripts/`；log 落 `logs/`；產物落 `data/`。無 ckpt／scratch 探針（本 session 全部計算都在記錄內完成）。

## 一、分組

| 組 | 檔 | 角色 |
|:--|:--|:--|
| L1 正典 | `01_reproduction_gate.py` | 重現閘（譜／`C_req`／天花板／引理 D） |
| L1 正典 | `02_dof_ledger.py` | dof 帳 ＋ 指派障（`abs(Δ)` 類 43／真群軌 22） |
| L1 正典 | `03_carrier_closure.py` | 載體封閉 K1–K7（容量／成員／null／秩／dof） |
| L1 正典 | `04_scheme_audit.py` | scheme 稽核（扇區 `C_f` 散度、缺口 vs 換算） |
| L1 正典 | `05_verdict.py` | 判詞裝配（二元）＋ 覆蓋完備 |
| L1 正典 | `07_support_k_capacity.py` | 殘留 Z4：ℤ-線性族容量／dof 交叉（k ≤ 2 容量綁、k ≥ 3 指派綁） |
| L2 分層 | `l2_independent_verify.py` | 獨立重算（複指數和／union-find／Fraction 消去／`K³=5K`） |
| L3 分層 | `l3_doc_crosscheck.py` | 文檔核（needle ↔ 獨立重算值） |
| 審計 | `06_audit_verify.py` | A1–A10 ＋ H1–H4 自寫審計器 |
| 驅動 | `run_chain.sh` | 全鏈重跑（`bash scripts/run_chain.sh`） |

## 二、逐支：產物 data × 文檔節

| 腳本 | 主要產物 | 對應文檔節 |
|:--|:--|:--|
| `01_reproduction_gate.py` | `data/01_reproduction_gate.json` | `docs/01 §二`（重現閘 15）、`§三`（引理 D）、`§四`（審計發現）；`final_result §關鍵公式` |
| `02_dof_ledger.py` | `data/02_dof_ledger.json` | `docs/02 §一–§三`、`§五`（審計更正 43 類／22 軌）；`final_result §結論` |
| `03_carrier_closure.py` | `data/03_carrier_closure.json` | `docs/03 §二`（K1–K7 表）；`docs/04 §三`（缺口） |
| `04_scheme_audit.py` | `data/04_scheme_audit.json` | `docs/04 §一–§四` |
| `05_verdict.py` | `data/05_verdict.json` | `docs/04 §五`（判詞）＋ `§八`（三層核）；`final_result §結論` |
| `07_support_k_capacity.py` | `data/07_support_k_capacity.json` | `docs/08`（容量表 k=1..4、交叉點 k=3、指派 bits）；`final_result §審計更正` |
| `l2_independent_verify.py` | `data/l2_independent_verify.json` | `docs/04 §八`（L2 9/9）；`final_result §檢查數` |
| `l3_doc_crosscheck.py` | `data/l3_doc_crosscheck.json` | `docs/04 §八`（L3 needle 核）；`final_result §檢查數` |
| `06_audit_verify.py` | `data/06_audit_verify.json` | `docs/06_audit_report.md`（本輪） |
| `run_chain.sh` | `logs/run_chain.log` | `README §執行狀態`（全鏈指令） |

## 三、外部（唯讀）輸入

| 外部檔 | 用途 | 狀態 |
|:--|:--|:--|
| `IDCM-v11.0…/m14_uds_assignment/data/mrB_phys_inputs.json` | 9 質量正典（PDG 2024） | 唯讀；A10 核存在性＋sha256 |
| `IDCM-v10.0…/open_problems_fresh/o53_cy3_reality/data/polytopes/cy36_98_intersection_full.json` | CY₃ `κ_ijk`（36³） | 唯讀；A10 核存在性＋sha256 |

## 四、缺口聲明（誠實）

- 無 ckpt／scratch 探針：本 session 未在 `~/idcm_ckpt` 產生任何 `probe_*.py`。
- `logs/*.log` 全部由腳本 stdout 落碟，重跑 byte-identical（見 `docs/06` §確定性）。
- `data/*.json` 之 `own_checks` 由各腳本自寫，供 A4（log ↔ json 計數）核對。

## 五、審計更正（append-only）

| 日 | 內容 |
|:--|:--|
| 2026-11-30 | `02_dof_ledger.py` 增 B2a/B2b/B2c（原 B2「43 軌」群論身份錯，改為 `abs(Δ)` 類 43 ＋ 真群軌 22）；`l2` I4 同步改為雙分類重核；`03` 之 K3 全枚舉改 float64 掃 ＋ argmin/argmax 以 dps50 確認（數字不變：`71.324824`／`58.309387`），執行時間由 3m34s 降至 12s |
