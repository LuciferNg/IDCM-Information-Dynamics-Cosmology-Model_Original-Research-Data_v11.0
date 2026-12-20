# M39 docs/06 — 腳本清冊（scripts manifest）

> 目的：逐支列「腳本 → data 產物 → 日誌 → 對應文檔節」，供 `scripts/90_audit_verify.py` 之 A1／A2／A3 核。
> 慣例（本記錄）：日誌放 `logs/NN.txt`（非 `data/log_NN`）；`.pre_R*` 為**修訂前版本**（原文保留，不作水位）。
> 零 git。

---

## 一 正典推導支（L1，8 支）

| # | 腳本 | 內容 | data 產物 | log | 文檔節 |
|:--:|:--|:--|:--|:--|:--|
| 01 | `01_reconstruction_gate.py` | G1 重現閘：A₅ 特徵標 ℚ(√5) 精確、正交 25/25、K1–K5（Λ²V 重數、m₄(Sym²)、m₅(Λ³)、m₁(Sym³)、98 恆等式、跡 134） | `01_reconstruction_gate.json` | `logs/01.txt` | docs/03 §一 |
| 02 | `02_block_structure.py` | G2 塊結構（Λ²V 逐塊、塊基、4\|4 特徵、對角／cross）＋ G4 Π_branch 自然性（Schur、「4」六讀法） | `02_block_structure.json` | `logs/02.txt` | docs/03 §二 |
| 03 | `03_grading_gate.py` | G7 分次閘（Schur λ⊢n≤6，MN 精確）＋ G8 標籤自由度（下界） | `03_grading_gate.json` | `logs/03.txt` | docs/03 §3.2 |
| 04 | `04_natural_bigrading_and_zoo.py` | G7-e 正典 (p,q) 分次、G9 樣本外 31 子集、G10 D₈₈ 階分佈 ＋ M37 現況 | `04_natural_bigrading_and_zoo.json` | `logs/04.txt` | docs/03 §3.1／§五 |
| 05 | `05_complete_pool.py` | G12 補完池（子集限制 Λ^k／Sym^k，Newton 遞推）＋ G13 標籤自由度重算（36@n2＝36、98@n3＝4）＋ G14 與 M24 互證 | `05_complete_pool.json` | `logs/05.txt` | docs/03 §3.2 |
| 06 | `06_m37_compat.py` | R5：M37 𝒪 邊界核（4 個 dim-98@k=3 等型聯集；非單塊／非群層／非 k=2 子集和；δ≡1 同質 deg=3） | `06_m37_compat.json` | `logs/06.txt` | docs/04 |
| 07 | `07_sign_side.py` | G15 #sign＝2、G16 A₅ 單（正規子群 brute force）、G17 二歧（Hom＝0／64）、G18 互補性、G19 8 之分解 | `07_sign_side.json` | `logs/07.txt` | docs/05 §一／§二 |
| 08 | `08_dim134_split.py` | dim-134 canonical 對象全掃（13 個）及其 (36,98) 等型分裂（0/13） | `08_dim134_split.json` | `logs/08.txt` | docs/05 §三 |
| 09 | `09_natural_selection.py` | N3：同構類數（36@n2 = 19、98@n3 = 2）、類間 Hom、End_{GL}(Sym²/Λ²) = 1、Hom_{GL}(Sym²,Λ²) = 0、自由度按類 5.25 bit | `09_natural_selection.json` | `logs/09.txt` | docs/10 |
| 10 | `10_natural_idempotent_and_carrier.py` | N2 等型投影 = 自然冪等（三模）＋ N5 換載體 242 族掃描（(36,98,1) 0 命中；h³⁰=1 陽性 11） | `10_natural_idempotent_and_carrier.json` | `logs/10.txt` | docs/12 |
| 11 | `11_schur_pool_official.py` | 完整 S_λ(⊕_S) 池（λ⊢n≤6 × 31 S ＝ 868 對）＋ 官方 N36@2（19 類／29 次）、N98@3（**6 類**／8 次）、n=4..6、自由度 6.8329 bit | `11_schur_pool_official.json` | `logs/11.txt` | docs/14 |
| 12 | `12_n8_joint_precheck.py` | N8 前置：單模張量不改重數（χ_{M⊗1}=χ_M）、目標 degree 需 deg(e)=0、非零賦值必改 Hodge 型（169 對唯一解） | `12_n8_joint_precheck.json` | `logs/12.txt` | docs/15 |

## 二 驗證支（非推導，入水位核）

| # | 腳本 | 內容 | data | log |
|:--:|:--|:--|:--|:--|
| 99 | `99_verify_all.py` | 重跑 01–08 並核「PASS 數」與 docs/03、docs/05 之水位一致；核 8 個 json 存在 | —（只印） | `logs/99.txt` |
| 90 | `90_audit_verify.py` | 本記錄自寫審計器：A1–A10 ＋ 四件套閘（A6／A7／A11／A12） | `90_audit_verify.json` | `logs/90.txt` |

## 三 缺口聲明（誠實）

```
· 本記錄 scripts/ 內**無** oneoff／probes 目錄；亦**無**獨立探針檔。
  所有臨時操作皆為「改檔用 heredoc／patch」，逐條對照（操作 → 落點）：
    ① 修 qconj（Galois σ ≠ 複共軛）           → 直接改 `01_reconstruction_gate.py`（正典支本身）
    ② 修 Λ²／Sym² 組裝（交叉塊屬兩者）        → 直接改 `02_block_structure.py`
    ③ 修 p_k 指數（按類階）＋ 加 ORDER／POWX  → 直接改 `03_grading_gate.py`
    ④ 加 all_dims 輸出欄                      → 直接改 `05_complete_pool.py`（輸出增補，族不變）
    ⑤ 修 diag 帳目（ΣC(d,2)=22）＋ G18-c 真讀池 → 直接改 `07_sign_side.py`
    ⑥ 修 own_types（用對象自身型集）          → 直接改 `08_dim134_split.py`
    ⑦ 修 99 之期望值比對（改由 data json 讀） → 直接改 `99_verify_all.py`
    ⑧ 四件套／清冊字串                        → patch 工具逐處改（每次 assert 命中 1 次），無 oneoff 腳本
  ⟹ 上述八項全部**已落在正典支內**，冇任何探針遺留在 ckpt／scratch。
· runtime 大檔：無（全部 json ≤ 300 KB）
· `.pre_R1／.pre_R2／.pre_R3` 為修訂前日誌，保留作自我否證證據，不入水位（A2 只認 `logs/NN.txt`）
```

## 四 水位（本清冊自報；權威值由 data json 匯總）

```
01 16/16｜02 13/15｜03 4/5｜04 9/10｜05 5/7｜06 5/5｜07 10/11｜08 1/3｜09 5/6｜10 3/3｜11 4/5｜12 3/3
ledger（12 支之和，不計 90／99）= **78/89**
90 之自身檢查另計（見 `data/90_audit_verify.json`）
```