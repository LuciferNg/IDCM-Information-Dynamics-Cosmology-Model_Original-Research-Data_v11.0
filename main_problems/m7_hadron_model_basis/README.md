# M7 — 強子模基展開：w_k(h) ⟹ ⟨O⟩ = w_1 − w_4

## 狀態: 🔴 closed / verdict **negative**（2026-10-26）

問「強子多夸克態在 `K_chain ⊗ K_tree` 基下之展開 `w_k(h)` 有無零參數結構式」。命題：味屬鏈模（`k∈{1,4,5}`）⟹ `ūu − d̄d ⟶ P_{k=1} − P_{k=4}` ⟹ `⟨O⟩_h = w_1(h) − w_4(h)`，並須零參數重現 BMW 三錨 `0.891 / 1.498 / 2.293`（`n_s = 0/1/2`，單調升）。

## 結果一句話

**`w_k(h)` 存在但退化為恒等**（整數定理 ⟹ `w_k` ≡ 價夸克數）；**`⟨O⟩ = w₁ − w₄` 雙重死**（定義層：v9 sector 表不含 u、d；數值層：sector 讀法 ⟹ `⟨O⟩≡2`、價夸克讀法 ⟹ `⟨O⟩≡1`，後者 `p = 3.96e−4`＝3.36σ）；
★ 最重要：**M2 已證「質量 = 加性泛函」⟹ IDCM 已註冊結構強制 `⟨O⟩ ≡ 1`，與 BMW 三錨衝突 3.36σ**，須上游裁定（M2 加性適用範圍／三體束縛，已 handoff）。

## 檔案

| 檔案 | 描述 | 狀態 |
|:----|:-----|:----:|
| `01_problem_record.md` | 問題陳述 ＋ §十 執行 timeline（8 輪） | ✅ |
| `final_result.md` | 判決摘要（T1 🟡／T2 🔴／T3 🔴；禁區；handoff） | ✅ |
| `SESSION_START.md` | 起手式（原文保留，頂部加完成標記） | ✅ |
| `docs/10_reproduction_gate.md` | R0 重現閘 **19/19**（含 mpmath 30 dps 打磨、weight 約定雙軌） | ✅ |
| `docs/11_definition_freeze.md` | R1 定義凍結（hash `883e91d5…92421`）＋ 語料 grep 證據 | 🔒 |
| `docs/12_r5_verdict.md` | R5 判死閘（K1–K8）＋ 4 項結構結果 ＋ 審計項 | 🔴 |
| `docs/13_file_deletion_audit.md` | 13:33 刪除事件審計：21 檔零缺失、6 檔離碟（全屬並行 session、全未 commit、6/6 副本在 scratch） | ✅ |
| `docs/14_rerun_verification.md` | 全 4 腳本重跑（JSON byte-identical）＋ 文檔數字 **88/88 PASS**；發現 3 個記錄層錯（已 append-only 更正） | ✅ |
| `docs/37_handoff_adjudication_20261203.md` | 入站 5 條裁定（M2／M11／M4／M20／M25）＋ 兩項自更正 | ✅ |
| `docs/36_stage_closeout.md` | **階段性 closeout**（`partial`）：四數、域內清零、域外三項、重開觸發器 | ✅ |
| `docs/35_residual2_and_completeness.md` | 殘留 #2 域內判死（`∂M/∂m_q ≡ 0`）＋ `𝒜` 完整性（答 M14 `N5`） | ✅ |
| `docs/34_number_provenance.md` | 數字溯源閘（3/3）：嚴格子串／半-ulp／四類登記檔；零孤兒 | ✅ |
| `docs/33_label_bridge_nogo.md` | 標籤→譜量橋 **零參數 no-go**（7/7）：路線窮舉 (a) 2.585 bit／(b) 新常數；`docs/32` #1 收口 | 🔴 |
| `docs/31_m2_identity_propagation.md` | M2 字面讀法傳播（6/6）：`λ≠0` 全族結構性排除；兩處 append 更新 | ✅ |
| `docs/32_unresolved_inventory.md` | 未推完開放問題總表（8 項：2 活口 ＋ 6 外部） | 🟡 |
| `docs/30_broken_ref_register.md` | 斷鏈引用登記（7 名／22 處：歷史離碟 ＋ M6／M10 跨記錄）；`07` D1 閘 | ✅ |
| `docs/29_m15_gate_scope.md` | M15 交接回核（15/15）：`3:16:41` 預算譜源以本 M 譜確認；A6 味盲閘範圍須帶 `F̂ ∈ 𝒜` | ✅ |
| `docs/28_flavour_blind_theorem.md` | **味盲定理**（8/8）：𝒜 味-blind ⟹ Δ0／s-d／u-c ≡ 0（一體＋兩體；946 對精確 ＋ 10⁷ MC）；判死味分裂之 M7 來源 | 🔴 |
| `docs/27_m5_operator_slot.md` | 回覆 M5 docs/52：Δ0 算子槽位需求；√5 = B-only fit；M7 缺「標籤層→譜量」橋 | ✅ |
| `docs/26_reverse_push_ban.md` | 撤回 3 封 v11→v10 反向推送；反向推送禁令＋同版本消化；08 §4 C4 閘 | ✅ |
| `docs/25_m2_m10_replies.md` | 回覆 M2 docs/02 裁定（R1–R4）＋ M10 D6：C4 恆真、互換律兩讀法分叉 | ✅ |
| `docs/24_session_handoff.md` | 本 session 結論之對外交付（M2／M5／O209 三封；含需求撤銷） | ✅ |
| `docs/23_m4_intake_recheck.md` | 回核 M4 docs/39：X 兩值不改判、B13 措辭更正（域={0,1,2}）、主殺法=n_s(K)=1 | ✅ |
| `docs/22_external_recompute.md` | 外部 em(K⁺−K⁰) 獨立重算（11/11）：KILL 確認；預言 ≡ (1−ϵ) 符號錯；⟨O⟩=a+b·n_s 亦死 | ✅ |
| `docs/21_incoming_triage.md` | register incoming 處置（3 封）：M4 KILL 之 M7 後果、N3 活口作廢、M10 兩封無新增供給 | ✅ |
| `docs/20_o209_assignment.md` | O209 唯一分配定理重建：唯一性真（1/362,880）但 u/d 內容 z=+8.07 被否證；與 O120 載體互斥 | ✅ |
| `docs/19_o120_import.md` | 引入 O120 `docs/06` u/d 扇區：獨立重建 29/29；落 M7 `⟨O⟩` 承重前提（單射性）＋ 反凑數閘（look-elsewhere p=0.336） | ✅ |
| `docs/18_m4_intake_receipt.md` | M4 `docs/33` 收件收據（三件式，7/7）；指正 N2 stale 引用、補 Σγ 結構證明 | ✅ |
| `docs/17_audit_full_chain.md` | 全鏈審計（A 結構／B 獨立重推導／C 記錄）；審計器自身兩處算法錯已修（§2.1） | ✅ |
| `docs/16_gap_closure.md` | 未推盡審計（R3／MC null／剛性／Q4／7-12）4 項全補；**撤回 `docs/12` K6「sector ⟹ ≡2」**；失配在斜率 4.19σ | ✅ |
| `docs/15_additivity_scope_verdict.md` | ① 加性適用範圍（容量／飽和攻擊）⟹ **NO-GO**；② **不獨立**（M2 唯一性禁止獨立束縛項）⟹ **單一 no-go**（§九 更正） | 🔴 |
| `scripts/02_r5_mode_content_nogo.py` | v1（歷史；R5 初版 7 檢查）。其輸出 `data/02_r5_mode_content_nogo.json` 與 `….v1.json` **byte-identical 重複副本**（legacy，docs/17 §A5 已記） | 📦 歷史 |
| `scripts/01_reproduction_gate.py` | 零 import 獨立重建兩體骨架 | ✅ |
| `scripts/02b_r5_mode_content_nogo.py` | 整數定理、χ²、非可加性、跨 M 核（v1 封存 `deprecated/`） | ✅ |
| `scripts/03_grep_evidence.py` | 概念詞證據 ＋ 凍結 hash | ✅ |
| `scripts/04_doc_consistency.py` | 文檔↔輸出檢查器（**111** 條 claim；ulp 由文檔精度推，零可調容差） | ✅ |
| `scripts/25_m2_structure_verify.py` | 違反量精確下界 ＋ M2 2^44 主張重算（8/8） | ✅ |
| `scripts/25b_probe_subset_sum.py` | 探針：最近 45 之子集和（dps60，輔助） | ✅ |
| `scripts/24_residual2_and_completeness.py` | 殘留 #2 ＋ `𝒜` 完整性（7/7） | ✅ |
| `scripts/23_number_provenance.py` | 數字溯源閘（3/3）：docs↔data 全 corpus；hex 誤配剔除 | ✅ |
| `scripts/22_label_bridge_nogo.py` | 標籤→譜量橋 no-go（7/7）：S₃ 軌道 6、log₂6 bit、係數反解 | 🔴 |
| `scripts/21_m2_reading_verify.py` | M2 互換律字面讀法（6/6）：閉式路線 ＋ 結構性排除定理 | ✅ |
| `scripts/20_m15_gate_check.py` | M15 回核（15/15）：γ_max/Σγ_odd/41/60/Ω 比 ＋ 946 身份 ＋ A6 範圍 | ✅ |
| `scripts/19_flavour_blind_theorem.py` | 味盲定理（8/8）：946 對精確零 ＋ 10⁷ MC bit-identical 零 | ✅ |
| `scripts/18_m5_operator_slot.py` | M5 docs/52 回核（6/6）：√5 地位、A_eff 標度、基底可行性 | ✅ |
| `scripts/17_sigma_budget.py` | 誤差預算回核（7/7）：σ_X 修正，canonical z=−9.76 | ✅ |
| `scripts/16_m2_adjudication_verify.py` | M2 裁定回核（9/9）：λ 族、互換律兩讀法、M6 樹核 | ✅ |
| `scripts/15_m4_intake_recheck.py` | M4 docs/39 回核（7/7）：X 兩值、n_s 定義域、M1@n_s=1 | ✅ |
| `scripts/14_external_recompute.py` | 外部 lattice QED em(K⁺−K⁰) 獨立重算＋判決（11/11） | ✅ |
| `scripts/13_ud_verdict.py` | u/d 指派生死判定（6/6）：兩載體各自處決 ⟹ NO-GO；X 不可預言 | ✅ |
| `scripts/12_o209_assignment.py` | O209 唯一分配重建（13/13）＋ 載體衝突 ＋ 對 M7 影響 | ✅ |
| `scripts/11_o120_import_verify.py` | O120 `docs/06` 引入驗證（29/29）＋ M7 應用（Part B） | ✅ |
| `scripts/10_watermark.py` | 檔案閉合水位生成器（live field；寫 `data/watermark.json`） | ✅ |
| `scripts/09_m4_receipt.py` | M4 交付收據核實（7/7） | ✅ |
| `scripts/08_handoff_matrix.py` | register handoff 收訖矩陣（唯讀 parse jsonl） | ✅ |
| `scripts/run_chain.sh` | 推導鏈 driver（預設 dry-run；`--run` 逐 script 執行並覆寫 log） | ✅ |
| `scripts/07_audit_full_chain.py` | 全鏈審計（**23/23**）：結構對稱／產物綁定／路徑衛生 ＋ L2 獨立重推導（sympy 符號微分、mpmath Γ、Fraction 正規方程、sympy eigenvals）＋ 四件套／水位／append-only | ✅ |
| `scripts/06_gap_closure.py` | 未推盡補推 G1–G6（**12/12**）：MC null 10⁷、家族可辨識性、Q4 判死、剛性、7/11 重現 | ✅ |
| `scripts/05_additivity_scope.py` | ① 容量／強迫共享搜索 ＋ ② pairwise-only 量級核（**10/10**） | ✅ |
| `data/` | 5 JSON ＋ 5 run log（含 v1 log 存證） | ✅ |

## 依賴

M4（`docs/28` 三錨／`docs/31` 密度插入否證／`docs/32` 發還原文）· M5（兩體徑向骨架、contact 項）· **M2（`docs/01` §2 加性質量泛函——本輪關鍵跨 M）** · O210（`𝒯`）· O216（色 = 嵌入層標籤）· v9 §D.1（味 sector 原文）

## 別名 ⚠️

調律者原話「開新m6」之時，**M6 = 尺度自由度定理（`m6_scale_dof_theorem`）已存在** ⟹ 本題開為 **M7**（`m7_hadron_model_basis`）。

## 註冊

pid `M7`（created 2026-10-26；closed 2026-10-26 verdict `negative`）
handoff ×3：→ **M2**（加性泛函適用範圍）· → **M5**（weight 約定 `N_dv²` vs `v²`）· → **M4**（`docs/29` p 值 3.96e−4；M1 後驗標記）

## 已封（2026-10-26 第三輪）

1. ~~M2 加性泛函是否覆蓋複合態~~ ⟹ **已答：覆蓋**（每模容量 6 > `N_q` 3 ⟹ 永不飽和）→ `docs/15`
2. ~~三體束縛 `E_bind^{(3)}`~~ ⟹ **不獨立**（M2 唯一性窮盡 ⟹ 冇束縛能槽位；量級核降為旁證）→ `docs/15` §九

## 審計（docs/17）

全鏈 `scripts/07_audit_full_chain.py` **23/23 PASS**：B 層全部改用**不同算法**重推（sympy 符號微分／mpmath 上不完全 Γ／Fraction 精確正規方程／sympy eigenvals），C 層四件套＋水位＋append-only（零內容消失）。

## 未閉合（下游／新結構需求，未開題）

1. ~~三體味奇頂點 `λ₃`~~ —— **撤回**（加入即放棄 M2 唯一性）
2. **連續夸克質量參數**（唯一活口） —— 現譜離散 ⟹ Feynman–Hellmann `⟨O⟩` 本身唔係 IDCM 內在量
3. Q4：s/d、u/c 之 sector 內細分（v9／P10 側）
4. M4：`⟨O⟩` 程序須重審（對應關係問題）
5. ~~味分裂（Δ0／s/d／u/c）之 M7 內來源~~ ⟹ **判死**（味盲定理，`docs/28`）：𝒜 味-blind ⟹ 分裂 ≡ 0（946 對精確 ＋ 10⁷ MC）；已由外部否證 ⟹ 分裂一律外部輸入（`X`、`A_eff`）
---

## ▶ 最新狀態（append-only，2026-11-23）

**verdict 未變**：🔴 negative（T1／T2／T3）。以下為 2026-10-27～11-23 追加結果（詳 `final_result` §最新狀態、`docs/19–31`）：

| 類 | 項 | 判 |
|:--|:--|:--:|
| 定理 | O209 唯一分配（`1/362,880`） | ✅ 但 0 bit（排序型） |
| 判死 | u/d 扇區指派 | 🔴 NO-GO |
| 判死 | 外部 em(K⁺−K⁰) | 🔴 KILL（canonical `z=−9.76`） |
| 定理 | **味盲**：`𝒜` 生成元皆 label-blind ⟹ `Δ0`／`s-d`／`u-c` ≡ 0 | 🔴 判死味分裂之 M7 來源 |
| 缺口 | 「標籤層（味）→ 譜量」標度橋 | 🔴 未註冊（阻 `Δ0`） |
| 確認 | M15 `3:16:41` 預算（`Σγ_odd = 44 = N_d`） | ✅ |
| 傳播 | M2 字面讀法 ⟹ `λ≠0` 全族結構性排除 | ✅ 依據回正 |

**開放問題清單**：`docs/32_unresolved_inventory.md`（8 項，含 3 項外部依賴）。
**閘門**：`07` 43/43、`04` 227/227、`08` 4/4。

---

## ▶ 水位與檔案（append-only，2026-11-25；四件套同一 block）

- **腳本 23 支**：`01_reproduction_gate`、`02_r5_mode_content_nogo`、`02b_r5_mode_content_nogo`、`03_grep_evidence`、`04_doc_consistency`、`05_additivity_scope`、`06_gap_closure`、`07_audit_full_chain`、`08_handoff_matrix`、`09_m4_receipt`、`10_watermark`、`11_o120_import_verify`、`12_o209_assignment`、`13_ud_verdict`、`14_external_recompute`、`15_m4_intake_recheck`、`16_m2_adjudication_verify`、`17_sigma_budget`、`18_m5_operator_slot`、`19_flavour_blind_theorem`、`20_m15_gate_check`、`21_m2_reading_verify`、`22_label_bridge_nogo`、`23_number_provenance`（計 24 名，含 `02b`）。
- **文檔 25 份**：`docs/10`–`docs/34`（連續編號）。
- **閘門**：`07` **43/43 PASS**（findings 0；C3 已改快照制，git 停用）｜`04` **234/234**｜`08` **4/4**（incoming 17/17 已回應、反向推送 0 未撤回）｜`23` **3/3**（全 corpus 零孤兒）。
- **register**：`M7` 無 `BLOCK-DRIFT`；本輪回執 M10（R23 數字更正）、M15（A6 回執）。
- **未執行 git**：依 2026-11-25 用戶明令（並行 session 共用 repo），本輪**零 git 命令**（含唯讀），全部改動已落碟待用戶統一 commit。

**▶ 殘留清零（append-only，2026-12-01）**：`docs/32` §一 #2（連續夸克質量參數）之**域內部分判死** —— `𝒜` 生成元不含 `m_q` ⟹ `∂M/∂m_q ≡ 0`，態空間 `2^44` 有限 ⟹ FH 之 `⟨O⟩` 非 `𝒜` 內在構念；餘下純屬 `M₀` 標度（O38／O170）。另答 M14 `N5`：`𝒜` 在「已註冊庫存 ＋ M6 `dof=1` ＋ body order ≤2」下**完備**（第三類只可新註冊）。詳 `docs/35`、`scripts/24`（7/7）。⟹ 本 M **域內已無未推項**。

---

## ▶ 水位與檔案（append-only，2026-12-01；四件套同一 block）

- **腳本 25 支**：`01`–`24`（含 `02b`）；**文檔 26 份**：`docs/10`–`docs/35`（連續），全部列 `README`。
- **閘門**：`07` **43/43 PASS**（findings 0；C3 快照制、零 git）｜`04` **240/240**｜`08` **4/4**（incoming 19/19 已回應、反向推送 0 未撤回）｜`23` **3/3**（全 corpus 零孤兒）。
- **域內判詞**：全部清零 —— `⟨O⟩ = w₁−w₄` 死（`docs/12`）｜`Δ0 ≡ 0` 味盲（`docs/28`）｜標籤橋 no-go（`docs/33`）｜FH 參數不存在（`docs/35`）｜`𝒜` 完備（`docs/35`）。
- **域外**：`M₀` 標度（O38／O170）、屏障能（M5）、世代計數（M15）—— 只 register 發還。
- **本輪 handoff**：回執 M2／M11；範圍更新 M12（`docs/15 §十一` 措辭、橋由「缺」升「no-go」、FH 顯式化）。
- **零 git**：依 2026-12-01 用戶明令（並行 session 共用 repo），本輪無任何 git 命令；全部改動已落碟待統一 commit。

**▶ 階段性 closeout（append-only，2026-12-01）**：verdict = **`partial`**（域內清零、域外三項待外部）。四數：`07` 43/43｜`04` 240/240｜`08` 4/4（incoming 19/19）｜`23` 3/3。重開觸發器 5 條見 `docs/36` §六（`M₀` 裁定／M5 `⟨1 除 r⟩`／`𝒜` 新生成元／M15 世代身份／`03`、`05` 去 git）。
