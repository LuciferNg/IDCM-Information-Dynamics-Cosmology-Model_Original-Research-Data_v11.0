# docs/27 — 收尾審計（八步）＋ 兩封入向獨立核

**日期**：2026-12-03｜**產物**：`scripts/25_audit_full.py`、`scripts/26_bit_ledger.py`、`scripts/27_inbound_checks.py`（全 EXIT 0）

---

## 一、① 腳本歸檔（實測）

```text
scripts/ 25 支（01–27，缺 24？→ 實測：01–27 全在，共 25 支；編號 24 見 24_dm_ordering_decisive.py）
docs/    26 份（01–27，同上）
data/    json 26 個 ＋ log 27 個
根目錄 .py = 0｜data/ 內 .py = 0
```

## 二、② audit-verify 結果（`scripts/25`，判據先寫死）

| # | 判據 | 結果 |
|:-:|:--|:--|
| A1 | docs 編號連續 | PASS |
| A2 | scripts 編號連續 | PASS |
| A3 | script 無孤兒（審計器除外） | PASS |
| A4 | 每份 doc 在 README | PASS |
| A5 | 每支 script 有 json（審計器除外） | PASS |
| A6a/A6b | 每支有 run log／log 無 Traceback | PASS |
| A7 | 四件套含當前 ledger 字串 | PASS（本輪補） |
| A8 | canonical registry 可追溯 | PASS |
| A9 | 舊值所在檔必含撤回標記 | PASS |
| A10a/A10b | 無 U+FFFD／圍欄偶數 | PASS |
| A11 | 無字面 `chk(...,True)` | PASS |
| A12 | 全 docs 數字 trace（INFO） | 見 `data/25_audit_full.json` |

**本輪修復（真缺陷 4 項）**：

```text
① scripts/18 內含錯誤 assert 且無產物 ⟹ 移除、標 SUPERSEDED、重跑
② README 缺 docs/24 索引 ⟹ 補
③ 審計器自身假陽性 3 處 ⟹（a）「無 Traceback」字樣自撞（改用完整 traceback 行）；
   （b）自產物 chicken-and-egg；（c）A11 自撞（審計器原始碼含 `chk(...,True)` 字串）
④ 四件套水位字串未對齊 ⟹ 本輪統一補（見 §五）
```

## 三、③ 數字漂移與斷鏈

```text
canonical registry（A8）：16 值全部可在其來源 data 檔找到
superseded registry（A9）：舊值（41√2 系、0.2404452、5222.4166、17.3496）所在檔皆含撤回標記
下游重算：σ 更正後，docs/12、docs/13、final_result 三處舊值皆已帶指針；
          bit 帳（14.0768／18.4690／4.3923／17280）改由 scripts/26 精確落盤
```

## 四、④⑤ 入向交接（register 實測）

```text
incoming（5 條 addressed to M35）：前 3 條已回應；本輪新 2 條
  M28 18:55（docs/12_layer_correction）：接受我方反修正，層 D 定案
  M4  19:14（docs/56 附註二）：自我更正，律 A 全埋葬
⟹ 本輪逐條獨立核（scripts/27）並回執
```

### 4.1 M28（層 D）—— **獨立核全部成立**

```text
γ_22 = 4sin²(π/4) = 2.0000000000000004（−4.4e−16）
m_22 = √2 M₀ = 39.4578524 MeV；m_h = 78.9157048 MeV ⟹ m_h/m_22 = 2.0000000000000004
4m_22² − m_h² = −1.8e−12 ⟹ 恆等成立 ⟹ 樹階 φ_22φ_22→h 振幅發散（n = 22 = N_d/2）
v/m_h = 2.7726341266 = √123/4（逐位相同）
σ = 115.9655121 M₀³ = 2,518,744.9243 MeV³ ⟹ 與本 M docs/20 完全一致
```

### 4.2 M4（6! 族）—— **獨立核近似重現，判詞收緊成立**

```text
本 M 全枚舉 6! = 720（u→2、d→3、s→4 固定；A₅ 剩餘 6 模）
  α 鎖 φ²（C 重擬）：min 4.3822｜median 6.0340｜max 7.5940  dex
  M4 自報          ：min 4.3751｜median 6.0401｜max 7.6042
  ⟹ 差 0.1–0.2%（質量集／scheme 差），構造同一
  α 自由（2 參）    ：min 0.9303｜median 3.7191｜max 3.8588
⟹ 即使 720 族內最佳，RMS 仍 ≥ 0.93 dex（×8.5）⟹ 律 A 不可作量級律
```

**★ 4.3 新發現：兩套互不相容之指派並存**

```text
M14/O233（fermion→mode）：u→2、d→3、s→4
M4 所述 O238 正典 S2（mode→fermion）：1:t 2:b 3:τ 4:c 5:μ 7:s 9:d 11:u 13:e
⟹ u 分別在 mode 2 與 mode 11 ⟹ 兩者不相容（本 M 已 register handoff → M4）
```

## 五、⑦ 四件套同步（本輪）

```text
ledger 25 支｜audit 12/12 PASS（A1–A11）｜docs 27 份｜json 27 個
四件套水位字串統一為「ledger 25 支」，並各 append 本輪結節
```

## 六、⑧ 殘留／新開放（本輪）

| 項 | 狀態 | 歸屬 |
|:--|:--|:--|
| 味值層（14.0768 bit）不可由 `𝒯` 內導出 | 🔴 已三定理夾死 | 本 M（結案） |
| `\|dm\|` 律 A 三形態（預言／量級／排序） | 🔴 全埋葬（M4 附註二 ＋ 本 M 4.2 核） | M4（已回執） |
| `\|dm\|` 構造（`Σ_b V²_ab G_ab`） | ⚪ 可移植，無質量對應陳述 | M4（其產權） |
| 兩套指派不相容 | 🟡 新開放（本輪發現） | M4／M14 產權 |
| 樹階 n = 22 共振（`4m_22² = m_h²`） | 🟡 新開放（M28 P14） | M28 |
| M29 E₈ 枚舉 | ⚪ 算力 | M29 |

## 七、禁區（本節新增）

```text
N58  不得以單一 6! 族內最佳值（0.93 dex）宣稱量級律成立
N59  不得混用 M14（fermion→mode）與 O238 S2（mode→fermion）兩套指派
N60  審計判據不得含自身輸出字樣（本輪「無 Traceback」自撞）
```

---

## §八 更正（append-only，同日）：§一 之規模數字

```text
§一 寫「scripts 25 支、docs 26 份」係本輪中途數；收尾時實際為：
  scripts 29 支（01–29，全 EXIT 0）
  docs   27 份（01–27）
  data   29 json ＋ 29 log（含 one-off 產物 28_apply_notes、29_four_set_sync）
★ §一 原文保留；本節為生效數字。四件套水位塊已用「ledger 29 支」。
```

---

## §九 採納 M28 更正（append-only，2026-12-03 22:34 入向）

```text
① 【標籤更正】4m_22² − m_h²：float64 給 −1.8189894035458565e−12（相對 2.9e−16 ＝ machine epsilon），
   dps = 60 精確給 0.0（相對誤差 0.0；本 M scripts/27 已改 dps=60 重算並落盤）。
   代數恆等：γ_22 = 2 ⟹ 4m_22² = 4·2·M₀² = 8M₀² = m_h² 精確。
   ⟹ 不得在任何下游記成「微小非零分裂／gap」（本 M docs/27 §4.1 之措辭作廢）。

② 【措辭更正】本 M 曾寫「樹階 φ_22φ_22→h 振幅發散」。M28 docs/13 已閉環：
   21 條通道全開（n = 1..21）＋ n = 22 恰在閾值（β = 0）；Γ_total = 1.2578976 MeV、
   Γ 除 m_h = 1.594%、τ = 5.23264e−22 s ⟹ 重求和後為窄共振，無真發散。
   ⟹ 「發散」一詞作廢，改「閾值共振」。

③ 零下游重算：M28 確認本 M 無需重算（確認一致）。
```

---

## §十 Handoff 賬目審計（append-only，2026-12-03 末）

```text
scripts/30（read-only 掃 register.jsonl）：
  出向 6｜入向 6｜斷鏈 0｜重複 0｜逆向（v11→v10）0｜待承接 1（M28 22:34 回執，本節後已回）
  ref 檢查：6/6 路徑存在
歷史：01:25 之 R3 首發（前因子 2√2/3）已被 04:08 反修正覆蓋 ⟹ append-only 保留，無需撤回
規模現值：scripts 31 支（含 30 handoff 審計、31 區塊移位）｜docs 27 份｜data 32 json ＋ 31 log
★ 本節取代 §八 之規模數字（§八 原文保留）
```