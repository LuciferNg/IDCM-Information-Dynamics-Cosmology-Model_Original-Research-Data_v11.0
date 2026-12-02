# M31 docs/04 — 第二輪 audit-verify（八點指令；2026-11-30）

> 本輪對象：本主題（M31）全推導鏈之腳本落碟、文檔記錄、數字一致、入向 handoff、四件套同步、殘留盤點。
> 證據：`scripts/05`（w=+3 獨立重推 22/22）｜`scripts/06`（三向一致 65/65）｜`scripts/07`（S5 defect-anchor）
> 產物：`data/05_w3_independent.json`｜`data/06_doc_data_audit.json`｜`data/07_s5_defect_anchor.json`
> 判準：`docs/01`（§九 新增 S5）｜邊界：**未寫入任何他 M 檔案**（跨 M 只經 register）

---

## §一 腳本落碟與文檔記錄（點 1）

```
scripts/ 7 支（01–07，全 .py，全可重跑）｜docs/ 4 份｜data/ 13 份（含 7 支 run log）
```

| 腳本 | 職能 | 記錄處 | 產物 |
|:--|:--|:--|:--|
| `01_scan_layer_tags.py` | S1／S3／S4 機械掃描 | `docs/02 §一–§五` | `data/01_scan_layer_tags.json` |
| `02_exact_identities.py` | 23 項精確核算 | `docs/02 §二 2.4／§四 4.3／§五 5.5` | `data/02_exact_identities.json` |
| `03_build_annotation_diffs.py` | 附註 diff（insert-only 檢定） | `docs/03` | `data/03_diffs.json` |
| `04_adjudicate.py` | 逐命中裁定＋雙向覆蓋 | `docs/02 §二 2.3` | `data/02_adjudication.json` |
| `05_verify_w3_88.py` | **本輪新增**：w=+3 88 簽名全枚舉獨立重推 | 本檔 §二 | `data/05_w3_independent.json` |
| `06_doc_data_audit.py` | **本輪新增**：判準↔腳本↔文檔↔數據三向一致＋套用狀態 | 本檔 §三 | `data/06_doc_data_audit.json` |
| `07_s5_defect_anchor.py` | **本輪新增**：S5 defect-anchor 掃描 | 本檔 §四 | `data/07_s5_defect_anchor.json` |

**「只存在 heredoc」之核查**：首輪早期之 inline 驗算（三類量分數、λ 各層比值、γ 兩約定和）**已全部落 `scripts/02`**（`06` B1 逐字核：文檔所載 11 個精確值皆可回溯 `data/02`）。本輪 07 之判準修訂（行級 strict／weak）亦已落腳本，非臨場代碼。

---

## §二 獨立重推 §二十四／D1（點 2 之一；`scripts/05` 22/22 PASS）

不引用 M14 之文字，直接按 `docs/49 §23.1` 之定義重算：

```
簽名 v = (rem, add₁, add₂, add₃)；rem ∈ 1..44；adds ∈ 多重組合(1..44,3) ⟹ 44 × C(46,3) = 667,920（全枚舉，3.8 s）
W(v) = ½ Σ_{ε∈{±1}⁴} (∏ε)[ε·v ≡ 0 mod 90]
值分佈：−1 18,592｜0 611,454｜+1 35,014｜+2 2,772｜+3 88｜Σw·count = 22,230｜零份額 0.915459935321595
w=+3：88 = 對角 44（(k;k,k,k)，k=1..44）＋ 反射 44（每項 (k; 45−k,45−k,k)）
      反射族 rem≤22 = 22｜rem≥23 = 22（§35.4 之 22＋22）
4-多重集讀法：相異 66（22 對塌縮，例 {1,1,44,44} ← (1;1,44,44) 與 (44;1,1,44)）⟹ 44＋22 = 66 ≠ 88
```

⟹ **D1 附註之兩項斷言皆由本 M 自算成立**（此前只引 §35.4）：
（i）88 = 44＋44 只成立於 rem 區分簽名；（ii）4-多重集讀法塌縮為 66。

---

## §三 三向一致審計（點 2／3；`scripts/06` 65/65 PASS）

| 組 | 內容 | 結果 |
|:--|:--|:--|
| A | 判準（`docs/01`）token／標註詞／λ／γ 記法 ↔ `scripts/01` 常數（19 項） | 19/19 ✅ 無判準-實作漂移 |
| B1 | 文檔所載 11 個精確值 ↔ `data/02` | 11/11 ✅ |
| B2 | 掃描計數（S1 62／12｜S3 187／≥2族 8｜S4 936／11）↔ `data/01` | **發現漂移 1**（見下） |
| B3 | 裁定 22／10／29、md 需附註 20、覆蓋 0/0 | ✅ |
| B4 | 7 份 diff、全 insert-only、+12/40/10/8/7/11/8、sha 齊 | ✅ |
| B5 | `scripts/05` 22/22、w=+3 = 88、多重集 66 | ✅ |
| C | D1–D7 套用狀態（marker 檢）＋ D1 anchor 未斷 ＋ §11.2:488／§11.4:514 原文處**仍無層標** | 量測完成（見 §五） |
| D | 落碟清單（7 腳本／4 文檔／13 產物） | ✅ |

**漂移修正（1 處）**：`docs/02 §4.2` 原寫「md 187 block：單族 176｜≥2 族 11」，實測 `fams≥2` = **8**（單族 179 = 176 single-fam＋3 FLAG-shared；≥2 族 8 = 7 mixed-tagged＋1 FLAG）。已就地修正為實測值並補 FLAG 4 之逐一裁定。**其餘 0 漂移**。

**斷鏈**：D1 之 anchor（`## §二十五 …`）仍在 `docs/49` ⟹ diff 可套；`6/7` 附註**尚未套用**（見 §五）。

---

## §四 S5 — defect-anchor 標註（點 6／8；新增規則，`scripts/07`）

規則（M30 `docs/07` 2026-11-30 note；調律者 2026-11-28 慣例）：**M₀ = defect anchor（理論缺陷／未閉合），非 axiom ⟹ 含 M₀ 之量禁稱「零參數」；引力／真空側 0-anchor。** 已寫入 `docs/01 §九`。

```
掃描：47 block／34 檔｜strict（同句）29｜weak（鄰行）18｜已帶 anchor 標註 14｜未標 33
```

**29 個 strict 命中裁定**：

| 類 | 數 | 內容 |
|:--|--:|:--|
| 已標（採納慣例） | 12 | M30 8 行、M8 4 行（`defect anchor`／`1 defect`／`非 axiom`） |
| 違規 | **6** | `m2 docs/01:79`（`Δm_n = M₀·γ_n（交換量子，零參數）`）｜`m11 01:32`＋`m11 docs/01:32`（C3 零參數鐵律之存貨含 `M₀/ħω_ring`）｜`m12 01:14`（M₀ 列入「零新參數」清單）｜`m28 01:17`（「截面零參數算盡」∧ `m_h = 4M₀/√123`）｜`m33 final_result:14`（路線關閉句仍以「零參數」修飾 `M₀ × 結構函數`） |
| 假陽性 | 4 | `m9 01:51`（明示絕對 `m_e` 仍需 M₀ ⟹ 原則上不可）｜`m11 docs/06:79`（明言 `k₀` **非**零參數）｜`m11 docs/02:52`（引述 C3 被違反之後果）｜`m21 final_result:11`（零參數宣稱屬 `N_d = 44` 之群算術；M₀ 只出現在同句後段 `N_O38` 附註） |
| meta（掃描敘述） | 7 | M30 自身之 P2 報告行（`final_result:167`／`SESSION_START:278`／`01:192`／`docs/11:4,40,53,56`／`docs/08:77`） |

**查重（skill 規則 7）**：`m2`／`m11` 之兩條已由 M30 於 2026-11-30 03:59:55 發 note 通報 ⟹ 本 M **不重複 handoff**，只記錄「已通報」。
**本輪新通報（未被覆蓋）3 條**：M12（`01:14`）、M28（`01:17`）、M33（`final_result:14`）。

---

## §五 入向 handoff／note 之處理（點 4／5）

| 時戳 | 來源 | 類型 | 內容 | 本 M 裁定 |
|:--|:--|:--|:--|:--|
| 11-29 02:17 | M24 | note | 指 M31 記 §11.2／§11.4 為 violation，但 M14 已於 11-26 更正；要求自行覆核 | **維持 violation**。量測（`06` C3）：§11.2:488、§11.4:514 **原文處仍無層標**（M14 之更正只在 §二十六／§三十七 另節）。M24 所述「M14 聲稱 0 命中」屬 §26 外部掃描語境，與本 M「引用處必標層」判準不同 → 兩者不矛盾，回復 note |
| 11-29 12:06 | M26 | handoff | 回執：D5 已落 `01_problem_record §十二`（§十一 被 R5 佔用），內容一字不改 | **收訖**（`06` C：D5 marker 已套用）；回 note |
| 11-30 02:29 | M30 | note | 提議 M₀ defect-anchor 納入 audit 規則 | **採納為 S5**（`docs/01 §九`）；掃描完成；回 note＋delta 3 條 |

---

## §六 影響分析（點 6）

| 變動 | 影響 | 重算？ |
|:--|:--|:--|
| M24 之覆核要求 | T1 判詞不變（6 處路徑／聚合 violation 中 §11.2／§11.4 維持；`06` C3 為證） | 無 |
| D5 落 M26 §十二 | 內容與 D5 規格一致；M31 記錄更新 marker | 無（M26 判詞不動） |
| M30 defect-anchor 規則 | 新增 S5；**不改** T1–T4 判詞（正交維度） | 無 |
| F1（16/41 雙對象） | 掃描：無任何記錄以 `16/41` 之「份額」值作耦合推導輸入 | 無 |
| F2（`λ_B ≠ 1/Ω_Λ`） | M28 `scripts/00` chk **斷言值正確**（只標籤文字誤）；無推導依賴該恆等 | 無 |
| F3（`Σγ=88` 雙重實現） | M26 已對賬同意；M28 §5.5 半整數扇區由 `scripts/02` D3 精確支持 | 無 |
| **本 M 產物之角色** | 全部為 audit 層（掃描／裁定／diff），**無下游推導引用 M31 之數字作輸入** | 無 |

⟹ 本輪**無下游推導需重算**；唯一未閉環者為「附註套用」（屬各接收 M），已以 register 追蹤。

---

## §七 四件套同步（點 7）

```
01_problem_record.md §十一（本輪）｜SESSION_START.md §五（本輪）｜README（結果段更新）｜final_result.md §八（本輪）
狀態：closed → 本輪 reopen 執行 → 再 close（verdict = closed；新證據 05/06/07）
```

---

## §八 殘留與新開放（點 8）

| 碼 | 項 | 狀態 | 去向 |
|:--|:--|:--|:--|
| RA1 | 附註未套用 **6/7**（D1–D4 → M14×3 檔；D6–D7 → M28×2 檔；D5 已套） | 🟡 追蹤 | register handoff 已發（11-28）；本輪 note 提醒 |
| RA2 | S5 違規 6 條之落地（m2／m11 由 M30 通報；m12／m28／m33 本輪新通報） | 🟡 待各 owner | 本輪 register note ×3 |
| RA3 | M29 `00_reproduction_gate` 用 /90 γ 表未標鏈名 | 🟡 informational | 已 note（11-28） |
| RA4 | M14 之「外部掃描 0 命中／不對外發還」與 M31 4 處引用並存（記錄層不一致） | 🟡 由 M24 handoff M14 處理 | M24 已發 handoff M14 |
| N1 | S5 之 `weak`（鄰行）18 條未逐條裁定（大表／跨行宣稱） | 新開放 | 留本 M 殘留台帳（門檻：需 M₀ 量清單） |
| N2 | v10.0 未掃（版本閘；v10 無 M14/M26/M28） | 邊界 | 不開 |
| N3 | 除 `M₀` 外之其它 defect anchor（如 κ 未裁定、M_P 1/1749） | 新開放 | 需調律者先定清單；本 M 不擅自擴 |

---

## §九 Register 事件與交付後 audit-verify（點 5／6 收尾）

| 時戳 | 事件 | 對象 | 內容 |
|:--|:--|:--|:--|
| 11-30 07:37 | `reopen` | M31 | 第二輪起（closed → reopened） |
| 07:39 | `note` | M24 | 裁定維持 violation（原文處無層標，`06` C3 為證） |
| 07:39 | `note` | M26 | D5 回執收訖（marker 已量測） |
| 07:39 | `note`+更正前條 | M12／M28／M33／M30 | S5 通報（M12／M28／M33）；M30 規則採納＋delta |
| 07:4x | `close` | M31 | `verdict = closed`（第二輪完） |

**交付後 audit-verify**（點 6）：`scripts/06` 重跑 **71/71 PASS**；register `check` = **HARD DRIFT 18**（低於 11-28 基線 20；`BLOCK-DRIFT 0`、`BLOCK-UNREGISTERED 0`）⟹ 本輪零新增漂移。
**下游影響**：無（見 §六）；S5 通報之三 M 屬記錄層標註，不涉其推導重算。

### 9.1 過程缺陷（自報）

`register.py --note` 之內容含反引號時，經 bash 雙引號傳遞會被**命令替換**展開，致部分文字流失（實錄：2026-11-30 07:39 對 M30／M12／M28／M33 之首發 note）。已在 07:40 逐條重發「更正前條（完整版）」並保留原文；register 為 append-only，故以附註更正而非改寫。
⟹ 今後 `--note` 一律用**單引號**且避免反引號（用『』）。

### 9.2 收尾補記（append-only）

- 07:4x `handoff` M31 → M26（回執確認）：清 M31 inbox 之「待承接」計數。`status --pid M31` 收尾 = **incoming 2／待承接 0**（兩條皆 `[已回應]`）。
- `register.py mirror` → `REGISTER.md` 564 rows。
- 最終 `check`：**HARD DRIFT 18**（`REF-MISSING 18` 全屬他 pid；`BLOCK-DRIFT 0`、`PID-NO-FOLDER 0`、`BLOCK-UNREGISTERED 0`）⟹ 18 < 11-28 基線 20，零新增漂移。
- git：`7c53fef`（本輪 16 檔，scoped add；`git show --stat` 已核只列 m31）。

### 9.3 更正（append-only；2026-12-03 —— 附註套用狀態＋量測 bug）

```
① 套用狀態更新：1/7 → 3/8
   D5 ✅ M26 01_problem_record §十二｜D6 ✅ M28 01_problem_record §十一｜D7 ✅ M28 SESSION_START §七
   D1–D4、D8 ⛔ 待 M14
② 量測 bug（自報）：scripts/06 原本用「附註（append-only；M31 記錄層審計…）」作 D6/D7 marker，
   而 M28 實際標題為「## §十一 M31 入站 handoff 附註（append-only，2026-11-28 D6）」／
   「## §七 M31 入站 handoff 附註（append-only，2026-11-28 D7）」⟹ 產生假「未套用」。
   已改 marker 為實際字串，06 重跑 77/77 PASS，D6/D7 判為已套用。
③ 教訓：套用狀態量測不可假設對方沿用自己 draft 之標題；marker 應以「對方檔案之實際字串」為準，
   並在首次量到「未套」時雙向核（對方 file:line 有內容但 marker 不匹配 = 量測錯，非對方未做）。
```
