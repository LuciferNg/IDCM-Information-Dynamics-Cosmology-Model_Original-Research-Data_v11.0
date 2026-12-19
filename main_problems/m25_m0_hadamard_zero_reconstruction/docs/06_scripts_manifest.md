# M25 docs/06 — 腳本清冊（manifest）＋ 產物／文檔對應

**日期**: 2026-11-30（收尾輪）｜清冊為 append-only；新增腳本一律在此加行並寫「更新節」
**用途**: 八步協議 ① 之機器可讀人類清冊。**本檔只列，不重跑**；重跑由 `scripts/run_chain.sh` 或逐支執行。

---

## §1 L1（正典推導，`scripts/[0-9][0-9]_*.py`）

| 腳本 | 檢查 | 產物 `data/` | 文檔節 | 一句 |
|:--|:--:|:--|:--|:--|
| `00_reproduction_gate.py` | **44** | `00_reproduction_gate.json` | `docs/01` §1／`docs/05` §3 | 重現閘：P1–P12（γ 三式／矩 90·272·912·3208·11600／零點乘積／Z 恆等式／M8 兩乘積／Chebyshev 恆等式／目標 dex／[REF] O31 `f_IDCM(0)` 與 41.9936 比值） |
| `01_zero_object.py` | **36** | `01_zero_object.json` | `docs/01` §1–§6 | **H1** 零點物件：譜 ⟹ `P = 2(T₈₈(x/2−1)−1) ∈ ℤ[x]`；零點＋重數；`P(−1)=L₁₇₆−2` |
| `02_moment_ladder.py` | **31** | `02_moment_ladder.json` | `docs/02` §1–§6 | **M25-T1** 全矩階梯閉式 `S_m = 4^m/2 + N_d·C(2m,m)`；`Q(w)`；EGF；m=N 之 `+N` |
| `03_forced_points.py` | **13** | `03_forced_points.json` | `docs/03` §1–§8 | **H2** 帶寬界／強制點分類／Lucas 階梯／64 點×4 目標盲測（0 命中） |
| `04_scale_theorem.py` | **17** | `04_scale_theorem.json` | `docs/04` §1–§7 | **H3** 標度協變、dof 記帳、T5、`I10` 跡歸一化、M₀ 免疫台帳 |

**L1 小計 = 44 + 36 + 31 + 13 + 17 = 141**

## §2 L2／L2′／L3（核對層）

| 腳本 | 檢查 | 產物 `data/` | 文檔節 | 一句 |
|:--|:--:|:--|:--|:--|
| `05_audit_independent.py` | **38** | `05_audit_independent.json` | `docs/05` §1–§2 | L2 獨立審計：顯式 88×88 整數 Laplacian（Bareiss）／數值對角化／正弦乘積／乘積形式強制點（不 import 被審腳本） |
| `06_doc_crosscheck.py` | **39** | `06_doc_crosscheck.json` | `docs/05` §3 | L3 文檔交叉核：log banner／JSON 總數／數字追溯／表 pipe 一致性／凍結合約完整性 |
| `08_inbound_handoff_recompute.py` | **26** | `08_inbound_handoff_recompute.json` | `docs/08` §1–§7 | 入站 handoff 影響重算：`E_kchain` 正典 A vs variant B（零重算之機核）；M30 0-bit 宣稱獨立重算；缺陷錨標籤覆蓋 |
| `09_m1_delta_co_propagation.py` | **10** | `09_m1_delta_co_propagation.json` | `docs/09` §D1.6 | IN-7（M1 δ 賬本回覆）獨立機核：`m = M₀·Σσ_nγ_n` ⟹ `δm/m ≡ δM₀/M₀`（彈性恆一、反演精度上限 = 粒子自身相對誤差、二元 σ 零傳播 vs 連續 σ 反向對照、與 I10 相容） |
| `10_m0_category_impossibility.py` | **10** | `10_m0_category_impossibility.json` | `docs/10` §1–§4 | **範疇級完備定理**：無量綱泛函對 M₀ 免疫（核恰 1 維）＋恰好一個質量即閉合標度；E8 證 M₀ 不在算子內 |
| `11_inverse_taylor_stability.py` | **13** | `11_inverse_taylor_stability.json` | `docs/11` §1–§3 | **逆泰勒三分**：精確層有效但冗餘／經驗層 Hankel `κ(44) = 1.7e84` ⟹ `δ* = 3.0e−87` 不可行／標度層範疇不可能；另附「`κ` 非標度不變」誠實負面 |
| `12_chebyshev_square_factorisation.py` | **12** | `12_chebyshev_square_factorisation.json` | `docs/12` §1–§3 | **M25-T7**：`P = 4(T₄₄²−1)` ⟹ 帶寬界成恆等式（下界 −4 取到、B 尖銳）＋45 相異零點／重數 43×2+2×1=88＋階梯＝Lucas 加倍 |
| `13_reflection_parity_factorisation.py` | **18** | `13_reflection_parity_factorisation.json` | `docs/13` §1–§3 | **M25-T8**：`P = (Q−2)(Q+2)`、`Q` monic deg 44 ∈ ℤ[x]；宇稱 sector 迹各 88；`Res = 2⁸⁸`；**矩退化至 k = 43、首次分裂 k = 44 差 176**；反射 sector 45/43（更正） |
| `14_o38_anchor_alignment.py` | **10** | `14_o38_anchor_alignment.json` | `docs/14` §2–§4 | **O38 唯讀對齊**（v10 零寫入）：`N_O38` 重算對齊；**缺口秩 1**（F_e／f_p⁻¹／M_Pl/M₀ 皆 μ 之函數）；**(T) 定位**：μ 不在任何譜泛函像中 ⟹ 譜／數論掃描範疇上註定 |
| `15_sector_moment_closed_form.py` | **11** | `15_sector_moment_closed_form.json` | `docs/15` §1–§3 | **M25-T10**：`p_k^(±) = N_d·C(2k,k) ± N·C(2k,k−N_d)`（k ≤ 87）；分裂於 k = N_d、精確界 = `2N_d − 1`（**導出 docs/02 之 m ≤ 87**）、首次失效 k = 88 偏差 +N |

**L2 小計 = 38 ＋ 26（L2′）｜L3 = 39**

## §3 審計（自寫，A1–A10 ＋ H1–H4）

| 腳本 | 產物 | 文檔節 | 一句 |
|:--|:--|:--|:--|
| `07_audit_verify.py` | `07_audit_verify.json` ＋ `logs/07_audit_verify.txt` | `docs/07_audit_report.md` | A1 腳本覆蓋／A2 doc→script／A3 data→doc／A4 log==json／A5 引用解析／A6 四件套水位／A7 舊水位豁免／A8 關鍵常數／A9 宣稱 vs 機核／A10 跨記錄字面依賴；H1–H4 衛生；數字 trace sweep |

**審計自身計數不寫入四件套**（四件套只寫「見 `data/07_audit_verify.json` 之 `result_line`」），
避免每加一條判據就要改四份檔。

## §4 oneoff／探針（`scripts/oneoff/**`；**不入** L1 glob）

| 檔案 | 產物 | 對應文檔節 | 狀態 |
|:--|:--|:--|:--|
| `oneoff/probes_M25/m25_probe.py` | 無 JSON（**doc-only**） | `docs/01` §5、`docs/02` §3、`docs/03` §1·§4 | 會話期探針重建版 |
| `oneoff/probes_M25/m25_probe2.py` | 無 JSON（**doc-only**） | `docs/03` §5·§6·§7 | 同上（修 89 因子索引後之第二輪） |

**缺口誠實聲明（不補寫）**：

```
· 兩支探針之原始檔曾在 session scratch（/home/wsl/.hermes/cache/scratch/），已被 24h 清理機制刪除；
  本清冊所存為【逐字重建版】。其輸出值已全部落入 docs/01–03 與正式腳本 data/；【不補寫 JSON】
  —— 事後補寫屬回溯污染。
· 無大型 runtime 產物（無 .npy／.h5／fit 檔）；本記錄全部 data 產物為純 JSON（≤ 數百 KB）。
· 備份不放在 scripts/（避免污染 A1 glob）：備份在 `_backup/pre_patch_*`，不屬交付層。
```

## §5 跑法

```
逐支：  /usr/bin/python3 -u scripts/NN_*.py            （record 根目錄為 cwd）
全鏈：  bash scripts/run_chain.sh                      （依 00→01→02→03→04→05→06→08→07 次序）
審計：  /usr/bin/python3 -u scripts/07_audit_verify.py （唯讀，除自身 data/logs）
```

## §6 更新節

- 2026-11-30（收尾輪）：新增 `08`（26）與 `07`（審計）；`00` 由 42 ⟹ 44（加 P12 跨記錄 [REF] 重算）；
  探針 2 支歸檔至 `oneoff/probes_M25`。原 §1／§2 計數已就地更新（清冊建立於同輪，無舊值需保留）。

## §7 更新節（2026-12-04，append-only；§1–§6 原文保留）

```
新增支：scripts/09_m1_delta_co_propagation.py（10 checks）→ data/09_m1_delta_co_propagation.json
緣起：IN-7（M1 → M25，2026-12-03 20:23:28）回覆本記錄之發還 N1（δ 賬本）
水位：ledger 244 → 254（08 = 26、09 = 10）
driver：run_chain.sh 之 CHAIN 已插 09（於 07 之前，令審計掃到其產物）
```

## §8 更新節（2026-12-04 第三輪，append-only）

```
新增支：scripts/10_m0_category_impossibility.py（10 checks）→ data/10_m0_category_impossibility.json
文檔：docs/10_m0_category_impossibility.md（判詞升級：路線失敗 ⟹ 範疇不可能）
水位：ledger 254 → 264（09 = 10、10 = 10）
driver：CHAIN 已插 10（於 07 前）
```

## §9 更新節（2026-12-04 第四輪，append-only）

```
新增支：scripts/11_inverse_taylor_stability.py（13 checks）→ data/11_inverse_taylor_stability.json
文檔：docs/11_inverse_taylor_three_layer.md（補完標題之「逆泰勒」側；docs/10 只封標度側）
水位：ledger 264 → 277（09 = 10、10 = 10、11 = 13）
```

## §10 更新節（2026-12-04 第五輪，append-only）

```
新增支：scripts/12_chebyshev_square_factorisation.py（12 checks）→ data/12_chebyshev_square_factorisation.json
文檔：docs/12_chebyshev_square_factorisation.md；docs/03 加 §附註更正（arccosh(L_m/2) 僅 m 偶）
水位：ledger 277 → 289（11 = 13、12 = 12）
```

## §11 更新節（2026-12-04 第六輪，append-only）

```
新增支：scripts/13_reflection_parity_factorisation.py（18 checks）→ data/13_reflection_parity_factorisation.json
文檔：docs/13_parity_factorisation.md（M25-T8；含 J8b 誠實負面：反射 sector 45/43 非 44/44）
水位：ledger 289 → 307（12 = 12、13 = 18）
```

## §12 更新節（2026-12-04 第七輪，append-only）

```
新增支：scripts/14_o38_anchor_alignment.py（10 checks）→ data/14_o38_anchor_alignment.json
文檔：docs/14_o38_anchor_alignment.md（v10 O38 唯讀對齊；零寫入 v10）
水位：ledger 307 → 317（13 = 18、14 = 10）
```

## §13 更新節（2026-12-04 第八輪，append-only）

```
新增支：scripts/15_sector_moment_closed_form.py（11 checks）→ data/15_sector_moment_closed_form.json
文檔：docs/15_sector_moment_closed_form.md（M25-T10；把 docs/02 之 m ≤ 87 由觀察升為求積精確界）
水位：ledger 317 → 328（14 = 10、15 = 11）
```

## §14 更新節（2026-12-04 第二輪八步收尾，append-only）

```
支集核：driver CHAIN 命中 16 == 磁碟 16（00–15）；oneoff probes 2（doc-only）
水位：ledger 329（00 44｜01 36｜02 31｜03 13｜04 17｜05 38｜06 39｜08 26｜09 10｜10 10｜11 13｜12 12｜13 18｜14 11｜15 11）
本輪記錄層修正：docs/04、05、07、08 加 §用語更正 —— 「除數 90」改述為「分母 90 = Σ_{n=1..44} γ_n」，
  依 corpus 正典（除數 88 ↔ 88 站環鏈；除數 90 ↔ Dirichlet ℓ²(Z₉₀)）；數值與公式不變。
```

## §15 更新節（2026-12-20，append-only）

```
scripts/14：10 → 13 checks（新增 P3d／P3e：第②層併入第①層之機核，M8 2026-12-20 指出）
水位：ledger 329 → 331
docs/14 新增 §9（三分 → 兩分：A = M₀-免疫層〔γ 之任何函數，d = 0〕／B = 純數巧合〔統計〕）
```
