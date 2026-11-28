# M32 — R14 溯源：m = 88 之 dim 40 vs φ(88)/2 = 20

<!-- registry
pid:     M32
title:   R14 溯源：corpus 記 m=88 之 dim 40，但 φ(88)/2 = 20 為上界
state:   closed
verdict: closed
flags:   opened-only; no-derivation
owner:   M32
created: 2026-11-27
updated: 2026-11-28
prereq:  M14 §四十七（12 之必然／R14）＋ §二十（dim 12 下界）
source:  調律者 2026-11-27「各自分派到新M另開session執行」；缺口出自 M14 docs/57 §十三 重修 ③
-->

> **狀態**: ⚪ 已註冊、未開推（只開不推）

---

## §〇 歸屬審計（fence）

| 事實 | 裁定 |
|:--|:--|
| 四鏈之 dim：m45 = 6／m90 = 12／m180 = 24／m88 = 40 | ⚠️ 前三者 = φ(m)/2 之一半（6,12,24）；m88 之 40 vs φ(88)/2 = 20 ⟹ **矛盾** |
| m = 88 之 γ 定義 | ⚠️ 若 m88 之 γ = 4sin²(kπ/88) 則 span ⊆ ℚ(2cos(2π/88))，次數 φ(88)/2 = 20 ⟹ dim ≤ 20 **不可達 40** |
| 是否已有主 | grep dim 40 之溯源 → 無 | ✅ 無主 |

**裁定**：開 M32（**溯源／可能係文檔錯**）。

---

## §一 問題陳述

| # | 問題 |
|:-:|:--|
| Q1 | corpus 之「m88 dim 40」出自何檔何輪？其 γ 定義係 `/88` 抑或別？ |
| Q2 | 40 可否由別對象解釋（如 span over ℚ of `{γ_n}` ∪ `{c_n}`；或 88 模之 Dirichlet 變體；或 40 = 44 − 4；或 40 = 2×20）？ |
| Q3 | 若確係文檔錯 ⟹ append-only 更正 ＋ register note（唔刪原文）|

---

## §二 待證命題（🔴 未證；判準跑前寫死）

| # | 待證 | 失敗判準 |
|:-:|:--|:--|
| T1 | 找到 dim 40 之原始計算（script ＋ data ＋ log） | 無原始計算 ⟹ 標「來源不明」，不得當事實 |
| T2 | 以同一 script 重跑，得數與 corpus 記錄一致 | 不一致 ⟹ 文檔錯 ⟹ 更正附註 |
| T3 | 若 40 屬別對象，明寫對象 | 唔能指明 ⟹ 標「未解」不標「錯」 |

---

## §三 已知前置

| 項 | 值 | 出處 |
|:--|:--|:--|
| dim 定理 | m=90：12 = φ(90)/2（上界）＋ 下界 ⟹ 定理 | M14 §四十七／§二十 |
| 族級 | m=180 ⟹ φ/2 = 24 ✓；m=45 ⟹ 6 ✓ | M14 §四十七 |
| 反例 | m=88 ⟹ φ(88)/2 = 20 vs 記 40 | M14 §四十七（R14）|

---

## §四–§七 路線／禁區／標準

| # | 路線 | 成本 |
|:-:|:--|:-:|
| R1 | 回溯 dim 40 之出處（grep `dim` + `40` + script 輸出）| 低 |
| R2 | 重跑該計算 | 低 |
| R3 | 若錯 ⟹ 附註＋note；若屬別對象 ⟹ 明寫 | 低 |

```
禁區：✗ 改原文（append-only）｜✗ 以 dim 40 作已證事實引用
標準：原始計算為準；無原始計算 ⟹ 標「來源不明」
```

---

## §八 狀態

```
state = registered（只開不推）｜verdict = -｜scripts 0｜docs 0｜data 0
```

---

## §九 相關文件

- M14 `docs/49` §四十七（R14 原文）、§二十（下界）

---

## §十 R-round 執行（2026-11-28；append-only，§〇–§九 原文不動）

| 支 | 腳本 | 閘 | 結果 | 證據 |
|:-:|:--|:--|:--|:--|
| 00 | `scripts/00_reproduction_gate.py` | G1–G5（庫自檢＋φ 表） | ✅ 10/10 PASS，EXIT 0 | `logs/00.log`、`data/00_reproduction_gate.json` |
| 01 | `scripts/01_exact_dim_span.py` | G1×6 ＋ G2 ＋ G3 | ✅ 8/8 PASS，EXIT 0 | `logs/01.log`、`data/01_exact_dims.json` |
| 02 | `scripts/02_structural_identity.py` | G1–G3（＋ deg γ₁ 全表為記錄列） | ✅ 3/3 PASS，EXIT 0 | `logs/02.log`、`data/02_structural_identity.json` |
| 03 | `scripts/03_object_identification.py` | G1–G5 | ✅ 5/5 PASS，EXIT 0 | `logs/03.log`、`data/03_object_identification.json` |
| 04 | `scripts/04_monotone_recheck.py` | G1–G5 | ✅ 5/5 PASS，EXIT 0 | `logs/04.log`、`data/04_monotone_recheck.json` |
| 05 | `scripts/05_provenance_scan.py` | G1–G3 | ✅ 3/3 PASS，EXIT 0 | `logs/05.log`、`data/05_provenance_scan.json` |

前置庫：`scripts/lib_cyclo.py`（分圓域 ℚ(ζ_m) 精確算術；Fraction ＋ Φ_m 歸約；零浮點）。

## §十一 判詞（T1／T2／T3）

| 問 | 判 | 證據 |
|:-:|:--|:--|
| T1 有無原始計算產生 40 | 🔴 **無** —— 唯一原創源 = M3 `scripts/09` 檔頭第 11 行（宣告句），全 corpus 資料檔冇任何「維數算得 40」記錄 | `docs/01`（05 G1/G3） |
| T2 重跑是否一致 | 🔴 **不一致 ⟹ 文檔錯** —— 精確算出 dim(m=88) = **20**；deg γ₁ = 20（結構必然） | `docs/02`（01 G2、02 G1） |
| T3 40 是否屬別對象 | 🟡 **可指明：176 鏈／ℚ(ζ₁₇₆)⁺（φ(176)/2 = 40），其 span 維數恰 40** | `docs/03`（01 G3、03 G1/G3） |

**總判：`m88 dim 40` = 別對象 ＋ 標籤錯。** 40 之真身 = φ(176)/2；m=88 真維數 = 20（= φ(88)/2）。
成因：γ_n^(88) = γ_{2n}^(176)（真命題）⟹ 誤以【環境域次數】代入【span 維數】。

## §十二 附帶發現（超出原題，本輪新增）

| # | 發現 | 級別 |
|:-:|:--|:--|
| R1 | M14 §二一 dim 欄第二處錯：m45 記 6，真值 12（φ(45)/2 = 24/2） | 🔴 |
| R2 | 「維數 ⟹ distinct δ」之「單調律否證」係**偽否證**：真 dim 下六鏈全合律（dim 8/12/12/20/24/40 對 δ 18/20/22/28/42/44） | 🟡 拆偽否證；律未證成（同 dim 12 有 δ 20 vs 22） |
| R3 | 「40」三義：φ(88)、γ₁ 最小多項式 e₁（=2·deg=40）、φ(176)/2 ⟹ 引用須帶對象標籤 | 🟡 |
| R4 | M3 該 script 16 PASS／0 FAIL，唯一未被閘檢者即檔頭錯句 ⟹ script docstring 須納入閘檢 | 🟡 方法 |

## §十三 殘留（雙字母＋數字）

| 碼 | 殘留 | 歸屬 |
|:--|:--|:--|
| MX1 | M3 `scripts/09` 檔頭第 11 行錯句仍存（M3 append-only，須 M3 名義加更正註） | → M3 |
| MX2 | M14 `docs/49` §二一／§二二 dim 欄兩錯（45:6、88:40）＋ `probes_m14/probe_oos_dim*.py` 檔頭 | → M14 |
| MX3 | 維數律須新鏈預註冊盲測（m ∉ 六鏈；先凍結 dim→δ 序預言） | 新 M／M14 R6 續 |
| MX4 | 「40」三義命名審計 | 文檔紀律 |

## §十四 推導時序索引（禁回溯污染）

| 序 | 動作 | 產物 |
|:-:|:--|:--|
| 1 | 重現閘（庫＋φ 表） | `scripts/00` → `data/00` |
| 2 | 精確維數六鏈 | `scripts/01` → `data/01` |
| 3 | 結構證（deg γ₁／ζ₁₇₆²=ζ₈₈／分形身份） | `scripts/02` → `data/02` |
| 4 | 40 之身份鑑定 | `scripts/03` → `data/03` |
| 5 | dim 欄兩錯 ＋ 單調律重檢 | `scripts/04` → `data/04` |
| 6 | provenance 掃描（鎖源） | `scripts/05` → `data/05` |
| 7 | 判詞／殘留落文 | `docs/00–05`、`final_result.md` |
