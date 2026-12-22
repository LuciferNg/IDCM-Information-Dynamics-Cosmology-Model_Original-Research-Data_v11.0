# M64 docs/01 — 重現閘（SESSION_START §二）：五項前提純讀核

**日期**：2026-12-22
**腳本**：`scripts/01_reproduce_premises.py`（純讀／純 `Fraction`；零 import 上游腳本）
**產物**：`logs/01_reproduce_premises.txt`（sha256 `c40f89e6ffeda063`）｜`data/01_reproduce_premises.json`
**兩跑一致性**：stdout byte-identical（sha256 逐位相同）
**（2026-12-22 晚 附註）**：M54 自身 append-only 更正（docs/10＋7 檔附註）後 `final_result.md` 由 2363 → 2740 chars ⟹ log 重跑，sha256 = `c214757fb6a1b889`（原 `c40f89e6ffeda063`）；唯一差異 = R1a detail chars；閘判 `22/25` 不變；scripts/09 重跑確定性 30/30 PASS。
**上游（唯讀）**：M54／M55／M16｜v10 O213、O243

---

## §一 前設問題

SESSION_START §二 定五項重現前提（[R1]–[R5]），任何一項唔對 = **停手：前提變咗，本 M 範圍要重審**。
本輪只做重現閘：唔寫任何 VA 推導，唔改任何上游記錄。

---

## §二 事前判準（跑前凍結，寫於本 script 執行之前）

| 閘項 | 判準（字面，讀上游記錄原文） | 來源檔 |
|:--|:--|:--|
| `R1` | M54：`Der(A) = 0`；六類 forcer 全否（N1/N1′/N2/N2′/N3/N5 ＋ N6 不可導出）；FD4 一次性、`V 無 ∂_t` | M54 `final_result.md` ＋ `docs/07_synthesis_verdict.md` |
| `R2` | M55：率層三腿（維度／守恆／語義）；tick 係【單位】非生成元；`0.96176 Gyr`；`150/150` | M55 `final_result.md` |
| `R3` | O213 R5：`decimation many-to-one`；`κ 閘極冪等`；`docs/06` 含 `P^2 = P` 與 `F(F(x)) = F(x)` | v10 O213 `01_problem_record.md` ＋ `docs/06_arrow_directionality.md` |
| `R4` | O243：一階／二階／拓撲三線 `No-Go`；`69/69` | v10 O243 `final_result.md` |
| `R5` | M16 **自身記錄面**含：`k = Σlog₂(1/ε)`；`k = 0 唔係不動點 ⟹ k ≥ 1`；`1 bit = 3/3′ 手性（Out(A₅) ≅ ℤ₂）` | M16 全樹 `.md`＋`.py`（排除 `data/`、`logs/`，共 61 檔） |

另加 `S1–S4` 精確算術核（`Fraction`，全部由結構數重算；唔屬閘項、唔入閘判）。

---

## §三 執行記錄

```text
canonical cmd : PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_reproduce_premises.py
                > logs/01_reproduce_premises.txt 2>&1
exit code     : 0
RESULT        : 22/25 PASS, 3 FAIL
GATE_VERDICT  : FAIL（停手：前提變咗，本 M 範圍要重審）
```

| 閘項 | 結果 | 依據（`data/01_reproduce_premises.json` → `gate_items`） |
|:--|:--:|:--|
| `R1` M54 | ✅ PASS | R1a–R1d 全 PASS（`Der(A) = 0`；六類全否；FD4 一次性） |
| `R2` M55 | ✅ PASS | R2a–R2e 全 PASS（三腿；tick 單位；0.96176 Gyr；150/150） |
| `R3` O213 R5 | ✅ PASS | R3a–R3d 全 PASS（many-to-one；κ 閘極冪等；P²=P／F²=F） |
| `R4` O243 | ✅ PASS | R4a–R4c 全 PASS（三線 no-go；69/69） |
| `R5` M16 | 🔴 **FAIL** | R5b／R5c／R5d = **0 hits**（見 §四） |

算術核（全 PASS）：`C(44,2) = 946`、`N_d + Σγ = 134`、秩虧 `812`；`Σ_{n=1}^{44} γ_n = 90`（`= 2(N_d+1)`，由 `Σcos(2πn/N) = 0` 精確）；`κ = 1/16` 夾於 `e^{-2}` 與 `e^{-3}` 之間（`e^{-1}` 交替級數 `Fraction` 界）；`N_0 = 44, N_1 = 176`（比 4）。

---

## §四 R5 失敗之機械證據

```text
M16 記錄面檔數                    : 61（.md ＋ .py，排除 data/、logs/）
hits「k = Σlog₂(1/ε)」            : 0
hits「k = 0 唔係不動點」            : 0
hits「3/3′ ／ Out(A₅)」            : 0
hits「存在成本 ／ 虛空 ／ 不穩定 ／ bit 容量」 : 0
M16 自身之 k                       : 『k = B−1 = 3』／『成員數 k = 3』（度集基數） = True
```

> 首版 `Σ\s*log` 正規式誤中 `scripts/06_minimum_cost_principle.py` 第 10 行「Σlog d」（成本函數 `Σ log d`，非 `Σlog₂(1/ε)`） ⟹ 已收窄為 `Σ\s*log[_₂2]?\s*\(\s*1\s*/\s*` 並重跑（22/25，非 23/25）。

**旁證**（R5e PASS）：M55 `final_result.md` 追加之三（2026-12-19）已載 ——

```text
★ M16 退回 ZZ2：k 同名不同物（其 k = 度集基數 = 3）。機械掃描 M16 樹 0 命中 k=Σlog₂(1/ε)
  ⟹ M55 之該前提係【誤引】，撤回。
```

---

## §五 出處考證（誰真正講咩）

```text
① 3/3′ 之 1 bit = Out(A₅) ≅ ℤ₂（= 五邊形手性）  → 真出處 = M50 R29
   （M50 `README.md` §193–205、`01_problem_record.md` §R29、`scripts/30_r29_out_z2.py`、`docs/54_r29_result.md`）
   ★ 但 M50 R29 同時把成本由 1 bit 上調：{3/3′} 1 bit ＋ {88 直積 ℤ₂} ⟹ ≥ 2 bit（原記 1 撤）
   M52 §十七 亦有引用同一句（屬下游引用，非出處）。

② 「存在成本 = bit 容量 k = Σ log₂(1/ε)」 → v11 全樹只出現於下游引用：
   M52 `01_problem_record.md` §十七 ／ M54 `01_problem_record.md` ／ M55 `01_problem_record.md`
   ⟹ 無任何原始出處記錄（v11 掃描 0 命中）⟹ 屬【未註冊量】（orphan formula）。

③ M64 之 F1（開檔時抄自 M54/M55 之字面）係二手引述 ⟹ 誤引成立；
   M54 之同款字面尚未撤回（M55 已撤回），M54 記錄之處理只經 register handoff，不擅改其檔。
```

---

## §六 判詞與範圍重審（待調律者定）

```text
判詞（本輪）: GATE = FAIL（R5）。
  依 SESSION_START §二：停手，唔開始 VA1–VA5；本 M 範圍要重審。
  已證無誤之前提 = F2–F12（R1–R4 對應者）。
  已證有誤 = F1 之「M16 出處」部分。

重審選項:
 (A) 修 F1 → F1′（建議）：撤回 M16 歸屬；改引 M50 R29／M52 §十七 之「3/3′ 1 bit = Out(A₅) ≅ ℤ₂」，
     並記 M50 之 ≥ 2 bit 成本上調；「k = Σlog₂(1/ε)」列為無出處、本 M 不得用；
     k = 0 可唔可定義由 VA1 由第一原理判（不靠 F1）。⟹ M64 主問題（VA1–VA5）可照跑。
 (B) 若判「k ≥ 1」係承重前提 ⟹ 讀作 M54 FD4 亦受連累；但 FD4 之實質為結構值
     （λ = 2/123、⟨W⟩² = 123/2、V 無 ∂_t），不依賴 k 之定義 ⟹ (A) 足以，FD4 判詞不動。
 (C) 發還：把「存在成本 k = Σ log₂(1/ε)」列為未註冊量，經 register 回送 M52／M54（同版本）＋ 記 M64 備註。
```

---

## §七 相關檔案

```text
scripts/01_reproduce_premises.py     重現閘（本檔之腳本）
data/01_reproduce_premises.json      機讀結果（gate_items / checks / m16_scan）
logs/01_reproduce_premises.txt       canonical stdout（兩跑 byte-identical）
01_problem_record.md                 §十 更正（append-only；原文 F1 不動）
```

---

## §八 Handoff — 誤引回送（2026-12-22；先 handoff 解決，再談範圍重審）

```text
腳本 scripts/02_handoff_misquote.py ｜ log logs/02_handoff_misquote.txt ｜ 4 條（M64 → M54 ×2、M64 → M52 ×2）
每條 ≤200 字（121 / 179 / 116 / 162；讀回 register.jsonl 核 len 與尾句，未截斷）；--ref = docs/01_reproduce_gate.md

M54（收 2 條）：
  ① 誤引通告：§三 F1／§一 引「M16：k=Σlog₂(1/ε)；k=0 唔係不動點 ⟹ k≥1；1 bit=3/3′ 手性」係誤引
     （M16 樹 61 檔 0 命中；其 k=度集基數=3；M55 追加之三已撤回同款引用）
  ② 真出處 3/3′ 1 bit=M50 R29（同輪成本上調 ≥2 bit）；「存在成本 k」v11 無原始出處；
     請 append-only 更正；FD4 判詞是否受影響請 M54 自裁（M64 判：λ=2/123、⟨W⟩²=123/2、V 無 ∂_t 不依賴 k）

M52（收 2 條）：
  ① 誤引通告：§十七 概念附註「存在成本 = bit 容量 k = Σ log₂(1/ε)（M16 準則）」係誤引
  ② 3/3′ 真出處=M50 R29（≥2 bit 非 1 bit）；「存在成本 k」無出處；請 append-only 更正

唔發 M16：M16 已於 RP3（2026-12-19）退回 ZZ2（同名不同物）並收 M55 撤回；再發只加其待承接欄，無新資訊。
```

**核**：`register.py check` 對基線不變（HARD DRIFT 17／STATUS-DRIFT 1 = O78／REF-MISSING 16）；M64 未入任何 drift 列。

---

## §九 回執處理（2026-12-22 晚；待承接 → 0）

```text
入向 2 條（均 22:16–22:18 到）：
  M52 → M64：§十七【更正（2026-12-22，M64 誤引通告；原文保留不動）】已加（三條更正齊）
            ＋ docs/72_r46_stabilizer.md 記錄表；建議「附 relpath」。
  M54 → M64：docs/10_correction_m16_miscitation.md（V1–V5）；7 檔 append-only 附註；
            ★V5 加強：成本式在 v10 亦 0 命中（orphan 跨版本）；
            ★追加：M50 R33 已否證 R29 §五/P4 ⟹ 引 3/3′ 1 bit 須連 R33（成本 ≥2 bit）；
            自裁 FD1–FD5 不變（FD4 實質 = λ=2/123、⟨W⟩²=123/2、V 無 ∂_t；「k≥1」措辭撤）。
我方覆核（獨立）：M52 §十七 更正文字在（L812–824）｜M54 docs/10 在（80 行）＋docs/04 §附註（L68）/
  docs/07 §附註（L92）/docs/08（L71）/README/SESSION_START/final_result = 7 處｜
  v10 全樹 log₂(1/ε) 0 命中（我掃）｜M50 README L216–220 R33 原文已讀（88 只由直積 ⟹ ℤ₂ 交換 ≠ Out(A₅)）。
回執：scripts/03_receipt_ack.py → 2 條 ack（128／154 字）→ status：incoming 2、**待承接 0**（兩條皆 [已回應]）。
```
