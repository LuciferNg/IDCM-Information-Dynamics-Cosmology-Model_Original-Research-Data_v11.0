# M40 SESSION_START — 關係格層（接手起點）

<!-- registry
pid:     M40
title:   關係格層：結構可否供質量之乘性關係（sum rule），而唔係數值比
state:   closed
verdict: negative
flags:   opened-from-M36-M38; relation-lattice; round1-done; r2-done; scan-form-closed; t4-nogo; t5-form-agnostic-nogo; r5-done; bit-lower-bound-8.98; handoff-out-6; reply-round-done; r6-topological-bit; r7-twist-sensitivity; r8-convention-robust; r9-sector-count-capped; r10-range-index-duality; r11-index-not-forceable; r12-sphere-downgrade; r13-loop-trades-modes; mera-closed
owner:   M40
created: 2026-12-04
updated: 2026-12-05
-->

> **狀態**：🔴 **closed / negative**（2026-12-05，四輪推完，全部在本 M 內、零交接）。→ **T5**：形式無關 no-go。
> R1（M₀ 族）＋ R2（非 M₀ 三族）掃描式全封；**T4 二分**（(A) `C_f` 有結構 ∨ (B) `C_f` 全等）兩支皆假
> ⟹ 任何關係命中 = 對 `C_f` 之額外輸入（1 條 = 1 bit），非結構預言。MQ5（味指數）**dissolved**：結論與指派無關。

## 一、一句話

> 三個「數值」路線（乘積譜／換載體／精確特徵值比）全封之後，**關係**（codimension-1 約束）係唯一唔受
> 111-bit 成本支配嘅預言形式。問：結構可否供 ≥1 條獨立乘性關係？

## 二、R2 輪（已執行，2026-12-05）

凍結判準見 `docs/01_r2_prereg.md`；結果見 `docs/02_r2_result.md`（17/17 PASS）。

```
✅ F1 φ^n（24 員）      ：12,096 combos｜命中 42｜E = 17.3 ｜best z3 = 0.0039
✅ F2 γ_a/γ_b（1892 員） ：953,568 combos｜命中 3,160｜E = 1,314｜best z3 = 0.0001
✅ F3 整數 n（12 員）    ：6,048 combos｜命中 28｜E = 10.9 ｜best z3 = 0.0950
⟹ 三族 b1 全 FAIL（E ≫ 0.01）＝彩票；b2 全 PASS 但零鑑別力（掃描式必有 z3 ≪ 0.3 假候選）
⟹ 判準層：E_single = 0.974685 > 0.01 ⟹ 掃描形式整體不可作證據（與族無關）
```

## 三、T4 收案與反駁條件（2026-12-05，本 M 內推）

```
T4  關係 m_i m_j = C m_k 成為結構預言 ⟺ (A) C_f 有結構關係  或  (B) C_f 全等
(A) 假：v10 O120（antecedent）+ M5/M7/M9/M26/M38 全判死；且提供 (A) 要 ≥1 bit，預算 = 0 bit
(B) 假：數據閘 max_f dev = 9.9996e−01（除錨定 t 外差 10%–100%）；成本閘 44P9 = 47.87 bit ≫ 0
T4 死 ⟺ 提供 (A)：{C_f} 之非平凡結構關係（非由 9 質量反解）
未涉：MQ2 加性（疑與 M26 §六 同型，禁重推）｜MQ3 三體以上（E 爆炸，不建議）
```

## 四、陷阱

```
① 為命中而加常數 = 擬合（每加一族，E 必升；必須重算）
② 1% 命中零鑑別力（M36 coverage(1%) = 8/8）
③ M₀ 有兩義：本 M 用錨值 27.9009145112 MeV（M1 §八 T1）；O239 之 0.033331 MeV 不可混用
④ 差值／加性關係與 M26 §六（差值讀法）同型 ⟹ 先核該判詞再動
⑤ 任何 M38 已封之 𝔽-閉合結論不得重推
⑥ ★ b2（best z3 ≤ 0.3）在掃描形式下零鑑別力 —— 見到「候選」先算 E，唔算 E 即等於睇彩票
⑦ E 之 L 必用 i≠j 真界 L0 = ln[(m_max·m_2nd/m_min)/(m_min·m_2nd'/m_max)] = 33.0292；用 m_max³/m_min³ 會低估 E
```

## 五、產物

```
scripts/01_relation_scan.py（8/8 PASS）｜data/01_relation_scan.json｜logs/01.txt
scripts/02_relation_scan_r2.py（17/17 PASS）｜data/02_relation_scan_r2.json｜logs/02.txt
scripts/03_dof_nogo.py（9/9 PASS）｜data/03_dof_nogo.json｜logs/03.txt
scripts/05_closeout_audit.py（8/8 PASS）｜logs/05.txt｜final_result.md（結論摘要，四態 🔴 否證）
docs/01_r2_prereg.md｜docs/02_r2_result.md（R2 ＋ T1–T3）｜docs/03_dof_nogo_prereg.md｜docs/04_dof_nogo_result.md（T4 收案）
docs/05_t5_prereg.md｜docs/06_t5_result.md（T5 形式無關）
```

## 六、本輪動手前須知（M40 scaffold 事故已於 2026-12-05 清理）

```
· scaffold 對 M-pid 唔適用（num_of 判 None ⟹ 當 theme pid ⟹ 建 v11-root/M40）；M 系列一律手建 main_problems/m40_*
· ✅ v11-root/M40 殘留已刪（取證見 01_problem_record §五·附註）；register pid 已正名 M40（舊 row 保留 ＋ alias）
· 本目錄 = 正典（git 已入庫）
```

## 七、T5 追加（形式無關 no-go，2026-12-05）

```
S1 作用自由 ⟹ 不變量環平凡 ⟹ 任何 C-無關之非平凡質量關係 = 0（乘性／加性／三體／光滑一律）
S2 乘性：非平凡 C-無關 = 0（5,376 個 C-無關者全部係 a=b 恆等）
S3 隨機 λ 不變次數 mult 0 / add 0 / three 0（/100）
S4 γ 空間：加性恰 21 條且全部係對偶恆等 γ_n+γ_{44−n} = 4；乘性重合類 0
S5 吸收殘差 ≤ 4.44e−16（三類形式）｜S6 每條關係 codim 1、預算 0 bit
⟹ MQ2（加性）／MQ3（三體）由歸約關閉，零重推（M26 §六／M33 判詞獨立吻合）
反駁條件：C-無關之非平凡質量關係，或 C_f 之結構式（docs/06 §五）
```
## §七 第五輪（R5）：奇支終判 ＋ bit 下界

```
前件：取偶 Z2 為真（γ_n(88)≡γ̃_2n(176) 殘差 0、奇模 0/44 落偶譜）；偶支已花於 γ_max=B=4
P1 奇支    🔴 格填 6/9 味出 10%｜有界 X_min=1547.84｜φ^k b,c 出 1%
P2 下界    🔴 「1 bit」否證：需 8.9773 bit，架構供 1 bit，缺口 7.9773
尺度算術    質量跨度 337,945.90 / γ 跨度 784.96 ⟹ C_f 跨 430.52（γ 只解釋 1/431）
腳本        scripts/06 7/7 PASS｜logs/06.txt（首跑 logs/06a_prepolarity.txt 原文保留）
```

反駁條件見 `docs/08 §6`（R-1…R-5）。**下一步入口**：奇支以外之未花 ℤ₂（R-5）。
交接（R5 後）：M15／M6／M37／M36／M41 五條 register handoff（ref=docs/08_r5_result.md）；本 M 無未發還項，R-1…R-5 反駁條件仍屬本 M。
## §八 同步段（2026-12-10 收口；本節為現行狀態，上節以下列為準）

```
輪次      R1（M₀ 族）→ R2（三族）→ T4（乘性二分）→ T5（形式無關）→ R5（奇支＋bit 下界）
          → R6（拓撲扇區）→ R7（twist 分級）→ R8（並集會計）→ R9（扇區上限）
          → R10（路徑族）→ R11（指數強逼）→ R12（球體）→ R13（迴路）
腳本      14 支（scripts/01–14；05 為收官審計）｜全數重跑 byte-identical
文檔      docs 24 份｜data 13 份｜logs 18 份（含 4 份首版錯版原文）
審計      scripts/05 8/8 PASS；全部輪次 104/104
register  closed / negative；incoming 13（全清、待承接 0）
          第三輪：M39（N8 三問，12-20）已答 ⟹ record §二十五
          第二輪回執：M6（分母約定）／M37（採納 N5）／M15（撤回 B2）／M41（終端）已回；docs/14 §6、docs/08 §10、record §二十四
判詞      質量關係層永久 negative；結構需求 D = 8.9773 bit；可動用容量 a = 0 ⟹ 缺口 8.9773；
          約定成本 c = 1 ⟹ 總外部輸入 9.9773（正典見 record §二十二；§七 之 7.9773 屬 R5 時期表述）
封閉側    chain 側（R5–R13）＋ tree 側（M14 §五十四 = 0 bit）＋ 關係層（T4／T5）
殘留      R10 逃逸口（0 參數規則 k_f = h(結構)）→ 另 session（見 M45 之形態，非本 M）
```

**入向已清**：M14 §54 之更新已落 `docs/08 §9` 與 `final_result`；M36 為終端回執（其明示無需再回）。
