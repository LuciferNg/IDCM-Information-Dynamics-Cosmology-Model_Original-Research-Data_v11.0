# M17 — Session 啟動文件（CMB 大尺度異常）

> **狀態**: ⚪ 已重新登記、未開推（2026-11-09 重寫）。承接時請完整閱讀本檔與 `01_problem_record.md`。
> **重寫原因**: 舊版 §2.1「A3 冷斑 2.6σ 真信號」已被 v10 P4 兩次獨立撤回（`docs/48` 著色依賴、`docs/55` null 錯）。詳見 `01_problem_record §0`。

## 所需 Skills

1. `planck-cmb-map-analysis` / `idcm-cmb-analysis`（核心）— SMICA 讀取、ud_grade、平滑、mask、NESTED/RING
2. `falsifiable-check-design`（含 `references/optimization-statistic-null.md`）— 最優化統計量之 null 設計
3. `idcm-cmb-null-testing` — GRF null vs permutation null 之區別
4. `idcm-audit-verify` — 四件套／傳播／水位
5. `idcm-problem-register` — register 生命週期（跨單元只可 handoff）

## 背景（一句）

v10 P4 嘅 A₅ 節點圖像已被否證（11 異常 **0/11**、A₅ 軸對齊全失敗）。
M17 唔係「換個方式救 A₅」，而係**由觀測異常清單出發**，問 v11 現有結構有無事前可算嘅預言。

## 前置資料

```
專案: IDCM-v11.0--Reality-Architecture/main_problems/m17_cmb_large_scale_anomalies/
docs/     # 空，待承接（每發現 → docs/NN_slug.md，append-only）
scripts/  # 空，待承接
data/     # 空；地圖用 env 連結（SMICA_MAP），勿硬編碼 /tmp

SMICA 全解析度（v10 側，只讀）:
  ../IDCM-v10.0--It-From-Beat/open_problems_fresh/o26_node57_region/data/smica_iqu_2048.fits
  （舊記錄稱 2,013,312,960 B、nside 2048；承接時自行核 byte count 與 npix=50,331,648）

SMICA 已降解析度（v10 側，只讀）:
  ../IDCM-v10.0--It-From-Beat/main_problems/p14_global_routing_table/data/planck_pr3/smica2.fits
```

## 已立事實（不可重推）

```
1. Planck 11 異常存在（觀測事實）
2. A₅ 節點圖像 0/11；A₅ 軸對齊全失敗（P4/docs/33）
3. 冷斑 −134.19 μK、位置 (209°,−57°)、R8=4.17° 係觀測事實，與假說成敗無關
4. 任何「用觀測方向反推 preferred axis」都係循環 —— 禁止（CQ5 已判死）
5. A₅ orbit 有 2 dof（種子）⟹ 「A₅ 對稱軸」唔唯一（P4/docs/72）
6. 60 dof 硬牆：節點級統計上限 <2σ；全天空二點統計更差（P4/docs/73）
```

## 陷阱（已踩過，勿重蹈）

| # | 陷阱 | 後果 |
|:-:|:--|:--|
| 0 | **引用 v10 結論前唔查撤回狀態** | 本次重寫嘅唯一原因。任何 v10 數字先查 `P4/final_result.md` ＋ `docs/48/55/63/67/72/73` |
| 1 | 直接引用 v10 數值 | 違反版本隔離；須 v11 重算 |
| 2 | 全天空無 mask 直接比 Planck 官方值 | 偏差可達 10×（如 S_{1/2}）；CQ1 必須用官方 mask |
| 3 | **permutation null 當宇宙學 null** | 固定節點值 ⟹ 抹掉宇宙方差 ⟹ 假陽性（P4 由 2.51σ 降至 ~1σ）|
| 4 | 用「隨機標籤」作最優化統計量之 null | 假陽性；必須「打亂數值後**重跑最優化**」|
| 5 | 忽略代表元非唯一 | BFS 著色 60 根 → 30 相異集；單一代表元可造出 3σ（P4/docs/48）|
| 6 | 多重比較不校正 | 11 異常 × 檢定量 ≈ 20+ 測試；須 Bonferroni/FDR |
| 7 | 事後選子集 | 必須事前註冊預言與閾值 |
| 8 | NESTED vs RING ordering | NILC/Commander 需 `nest=True` + `reorder(n2r)`；SMICA 係 RING |
| 9 | 單位混淆 | Planck 地圖係 **K**（注入 μK 要 ×1e−6）；`w(θ)` 在 K²（顯示要 ×1e12）|

## 輸入門（開工前必答）

每一子問題開始前，先書面回答「用邊個 v11 常數、為何係佢」。

```
CQ1  唔需要（純觀測）          → 可直接開
CQ2  原初譜 IR 端屬邊個常數？   → 答唔出 ⟹ 🔴 無預言
CQ3  v11 手性／宇稱算子存在嗎？ → 答唔出 ⟹ 🔴 無預言
CQ4  M6 dof=1 能否給 σ²_16？    → 答唔出 ⟹ 🔴 無預言
CQ5  已判死（冇 preferred axis）
```

## 首步（建議順序）

1. 取 Planck 官方 mask（`COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits`），建 `data/maps/`
2. 跑 CQ1：自家 11 異常基線（mask 版），與 Planck 官方值對照表（偏差 <5%）
3. CQ1 通過 → 逐項過輸入門（CQ2/CQ3/CQ4）
4. 三項皆答唔出 ⟹ 按 `01_problem_record §6` 以 negative 閉合

## 邊界

- 本 M 只做觀測層檢驗；群選擇 → M16（已 closed）；DM/DE → M10；味 → M12–M14
- 不得在其他 M/O 目錄寫入任何檔案；跨單元只可用 register handoff
- 每發現 → 獨立 doc（`docs/NN_slug.md`），append-only

---

*建立: 2026-11-05｜重寫: 2026-11-09｜承接: 2026-11-30（已收尾）*

---

## 本 session 完成（2026-11-30，append-only）

```
① 腳本：scripts 8 支正典（01–08）＋lib_m17（共用統計庫）＋scripts/oneoff/ 診斷探針；全部落 scripts/
② 審計：scripts/08_audit_verify.py（A1–A10 ＋ H1–H4）⟹ 見 docs/05、data/08_audit_verify.json
③ 數字無漂移：所有引數皆有 data/*.json 落盤；docs/02 §3 記錄三個 healpy 慣例陷阱及機器判據
④ 入向：7 條（M12×1、M16×1、M22×5）逐條處置 ⟹ docs/01 §1
⑤ 回執：以 register handoff 回 M22／M12／M16
⑥ 交付後影響：三通道判詞涉及 v11 CMB 預言層（屬 M22 交付面）⟹ 只回執、不代改其檔
⑦ 四件套：01_problem_record（§10）／本檔／README／final_result.md 全部同步
⑧ 殘留／新開放：docs/06（6 項殘留、4 項新開放；最值博 = NA-1 v11 有無替代 CMB 載體）
```

### 判詞（一句）

**v11「A₅ 不變場」之 CMB 預言層三通道全被 Planck PR3（SMICA）否證**：
`f`（模型 ℓ≤5 恰零）4.904702414741901σ；`κ₃` χ²=183.511（7/9 判死）；零位帶 6/10 判死（ℓ=17 達 5.15σ）。

### 承接者注意（新踩之坑，已入 docs/02 §3）

```
1 healpy 實場 alm 係 1D packed、索引 **m-major**（非 l(l+1)/2+m、非 l²+l+m）⟹ 用 hp.Alm.getlm 建表
2 hp.smoothing / alm2map 一律回 RING（餵 NESTED 之圖會靜默出錯）
3 camb get_lensed_scalar_cls 回 D_ℓ 而非 C_ℓ
4 multiprocessing.Pool ＋ fork ＋ healpy pixel-weight 快取 ⟹ 死鎖（改獨立進程分片）
```

---

## closed 後追加（2026-11-30，append-only）

```
scripts 12 支（09–12：A₅ 表示論／u_ℓ 通道／F_lad＋相干／三分法）｜data json 12 個｜docs 7 份
docs/07：不變性層級更正（不變協變量維數 4/8/11 ⟹ 不變 ≠ 等向、u 模型值非 1）
         T1 不變×Gaussian 否證（F_lad 觀測 0.3447340095014572 vs 模型 1）
         T2 非 Gaussian 形狀通道＝唯一零參數未檢｜T3 SSB 結構已核（12 真空、66 壁型、域尺度 1 dof）
判詞不變：falsified（三通道）
```

### closed 後追加（第二輪：T2 通道）

```
scripts 13 支｜data json 13 個｜docs 7 份｜13_bispectrum_a5_shape.py（偶 ladder 32 個三線性）
ρ_obs 0.355634090956861 vs 模型 1；null 0.22681210355194822 ± 0.12953809964397056；z 0.994471802187727
⟹ 純不變死、分量上界 17.3%（95%）
```

### closed 後追加（第三輪：T3 解鎖）

```
scripts 14 支｜data json 14 個｜docs 7 份｜14_domain_scale.py
ℓ_d = 88/2 = 44 = N_d（環＝大圓 ⟹ λ_sync = 2πR_world/88；D_A ≈ R_world）
ℓ=44 帶：r_obs 0.8115590018793367 vs null 0.7991018567625345 ± 0.04867898697085663 ⟹ z 0.25590395141665717
上界：域壁 ≤ 6.67% ΛCDM 帶功率（95%）
奇 ladder 群平均構造：自核 FAIL（0.513762／0.28105／0.24844≠1）⟹ 已移至 oneoff、取證 data/abort_14_odd_ladder.json
```

### closed 後追加（第四輪：T3 缺陷型判定）

```
scripts 15 支｜data json 15 個｜docs 7 份｜15_defect_type.py（5/5 PASS）
A₅ 離散（最小角 72°）｜頂點軌道 12｜一般向量軌道 60
⟹ 域壁 vs texture 之判別 = 勢能對稱群（A₅ 或 SO(3)）；振幅仍需壁張力
```

### closed 後追加（第五輪：u 剖面與 ladder 延伸）

```
scripts 16 支｜data json 16 個｜docs 7 份｜16_u_profile.py（13/13 PASS）
ladder ≤ 60：ℓ≥30 全屬 ladder（dim 44 = 1、40/46 = 2）⟹ 零位帶約束只到 ℓ=29
U_obs 0.34653596691720945 vs null 0.3309228265845667 ± 0.150811143766371（z 0.1035）
⟹ A₅ 不變分量總量 = 模型之 3.5%，與 GRF 無法區分
```

### closed 後追加（第六輪：T2 收緊）

```
scripts 17 支｜data json 17 個｜docs 7 份｜17_bispectrum_wide.py（8/8 PASS，N=200）
ℓ 集 10 個 ⟹ 186 三線性｜3j = Racah 向量式（vs sympy 7.436e-10）
q95 0.27811552469699696 ⟹ 上界 7.73%（原 17.3%）｜rho_obs 0.19420889777881972
```

### closed 後追加（第七輪：八步第三次複核收官）

```
四件套水位：scripts 17 支｜data json 17 個｜docs 7 份
審計 15/15 PASS｜trace_sweep 孤兒 0（識別碼遮罩已修入 skill 腳本）｜ledger 148
register：M17 closed／falsified｜入向 9 全已回應｜待承接 0
殘留：RA-1／RA-2（本 M 可續）、RA-3（上游）、RA-4（方法學）、RA-6（治理）、RA-7 已修
新開放：NA-5／NA-6（勢能側）、NA-7（ℓ≥30 多重度選擇規則）、NA-8（L_ring=2πR_world 未獨立驗證）、NA-9（奇 ℓ 群平均）
零參數可續推項 = 0（除 NA-7／NA-8 需先立新結構）
```

### closed 後追加（第八輪：殘留攻堅）

```
scripts 19 支｜data json 19 個｜docs 8 份｜docs/08_residual_push.md
RA-2 閉：ZF 合併統計量（免多重比較），模型 z = −4.602479843902655σ；obs 0.7234030081323295（p_lower 0.06625）
RA-1 閉：MASTER 截斷掃描 ⟹ 殘留非截斷（0.965422→0.965346）；f_corrected 漂移 ≤ 7.360e-05
        ⚠ 06 之「~9% 殘留」= 單 seed 散射；真殘留 ≈ 3.5%
```

### closed 後追加（第九輪：NA-7 攻堅）

```
scripts 21 支｜data json 21 個｜docs 9 份｜docs/09_invariant_basis_and_na7.md
20_invariant_basis：多項式基底與字符法對齊 ℓ≤48（資產可複用）
21_shape_subspace：ρ_W null floor 0.8412812455335543（幾何下限 0.3146046872108187）⟹ 高 ℓ 延伸 no-go
T2 形狀上界 7.73% 定為最終值
```

### closed 後追加（第十輪：NA-8／NA-9）

```
scripts 23 支｜data json 23 個｜docs 10 份｜docs/10_na8_na9.md
NA-8：L_ring = 2πR_world 由代數推出（k_n、ω_ring=c·k_1、c=R·ω_ring）⟹ ℓ_d = 44 不再靠假設
      殘留：T_ring 84.637 vs 2π/H₀ 91.142472（偏 −7.138%，上游 ω_ring/T_ring 定義）
NA-9：🟢 閉 —— 奇 ladder 通道建成，U_odd 0.015549468179893118（z −1.2529613424070876）⟹ 無 A₅ 不變模
```

### closed 後追加（第十一輪：T3 去偏）

```
scripts 24 支｜data json 24 個｜docs 11 份｜docs/11_t3_debias.md
T3 域壁上界：6.67%（pseudo）→ 8.11%（去偏，95%）；obs z 0.5693550045587864 ⟹ 仍無 excess
管線殘留偏差 ℓ≈44 為 +2.870%（由 null 吸收）
```

---

## 階段性 closeout（2026-11-30，append-only）

```
狀態：本階段**推盡**（CMB 側零參數可續推項 = 0）｜commit f9a222e（146 檔）
水位：scripts 24 支｜data json 24 個｜docs 11 份｜ledger 189｜審計 15/15 PASS｜trace 孤兒 0
register：closed／falsified｜入向 9 全 [已回應]｜待承接 0

三通道終值：
  T1 不變×Gaussian  🔴 否證 —— F_lad（模型 1）／R（模型 1）／零位帶合併 ZF 模型 z −4.602479843902655σ
  T2 純不變死      —— 形狀上界 0.07734824507748593（ℓ≤28，終值）／u 通道 ≤ 3.5%（含奇 ladder A₅ 不變模）
  T3 SSB           —— ℓ_d = 44 = N_d（NA-8 代數推出）／域壁上界 0.08109263266752165（8.11%，去偏）

重開條件（任何一項落地即恢復推導；本檔不主動追）：
  ① 勢能對稱群判定（NA-5）⟹ 定 T3 缺陷型（A₅ 離散 = 域壁／SO(3) = texture）
  ② 壁張力 σ 與域體積分數（NA-6）⟹ 定 T3 振幅，直接與 8.11% 上界對撞
  ③ 質量→ΔT/T 通道（RA-3）⟹ σ²_16 絕對值可判
  ~~④ ω_ring／T_ring 定義（NA-10）~~ ⟹ **已撤（2026-12-02）**：7.138% 係 h 投影 1−π/44，非缺口
  ~~① 勢能對稱群（NA-5）~~ ⟹ **已判（2026-12-03，M16）**：對稱群 = U(1) ⟹ 域壁無載體；缺陷 = 弦
  ⑤ 偏極 beam ＋ Q/U（NA-11）⟹ EE／TE 三通道可開（現只餘 ℓ≤10）
  ⑥ ℓ≥30 多重度選擇規則（NA-7 判 no-go）⟹ 若出現非任意規則，T2 上界可再收緊

禁：無新結構時重跑既有通道（屬工具性重複）；以觀測反推 L_d 或 σ
```

---

## 2026-12-02 入向處理（第五輪，append-only）

```
處理 5 封：M6×2（NA-8 降級裁定、NA-10 撤更正）｜M22×2（回執、ℓ=58 基底請求）｜M16×1（CQ5 回執）
本輪新增：scripts/25（6/6，基底至 ℓ=58）｜scripts/26（4/4，NA-10 投影核）｜docs/12
狀態語義更新（判詞不變）：
  · T3 位置 ℓ_d = 44 = 88/2 係**定義級恆等**，條件於「環＝大圓」⟹ 不再稱「結構固定」
  · NA-10 撤 ⟹ 時間扇區無缺口；重開條件由六項減至五項
入向 14 條：本輪後全部 [已回應]，待承接 0
```

---

*§2026-12-02 append｜append-only*

---

## 2026-12-03 入向處理（第六輪，append-only）

```
處理 4 封：M6 ACK（零動作）｜M16 NA-5 判（域壁無載體 ⟹ T3 口徑改）｜M22 請求（κ₃ 高 ℓ 遮罩版）
本輪新增：scripts/27（7/7 PASS，N=200）｜docs/13
T3 口徑：8.11%（0.08109263266752165）改稱「ℓ = 44 帶之 excess 上界」，不作 W-field 缺陷約束
κ₃ 高 ℓ：obs |z| ≤ 0.973（與 GRF 相容）；模型區間 = 14–18× GRF sd ⟹ 遮罩版零判別力；
        M22 之「|κ₃| ≤ 1.4e−3 ＋ 9.45σ」不可重現（已請其提供完整定義式與 ℓ=42 對數示例）
重開條件：①（NA-5）已解 ⟹ 餘四項：NA-6 σ｜RA-3 質量通道｜NA-11 偏極 beam＋Q/U｜NA-7 高 ℓ 規則
```

---

*§2026-12-03 append｜append-only*

---

## 2026-12-04 入向處理（第七輪，append-only）

```
處理 6 封：M31 發還（N_d 誤寫）｜M22 兩封（κ₃ 更正＝對方實作缺陷已定位；三項新結果）｜M16／M12／M6 回執
本輪新增：scripts/28（8/8，精確整數列舉 ℓ≤3000）｜docs/14
更正：scripts/14 docstring「N_d = 88/2」→「N = 88 為鏈長；N_d = N/2 = 44」（輸出未變）
κ₃：判詞「零判別力」保留；「不可重現」升級為「已定位（實/複基底混用）」
階梯定理：恆等／C1／C2／C4 機核通過；**C3（m≥2 ⟺ ℓ≥60）被推翻** —— ℓ<60 已 15 個 m≥2
判詞不變；下游零重算
```

---

*§2026-12-04 append｜append-only*
