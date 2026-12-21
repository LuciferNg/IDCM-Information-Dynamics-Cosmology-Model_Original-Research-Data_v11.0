# M30 — M₀ 標度兩活路線（只開不推）

前提：M₀ 缺口 = `M_Pl/M₀`；零點重構已否（M25）。
本 M：抄實兩活路線 ⟹ dof 核 ⟹ 判生判死（二元，禁「需裁決」）。

---

## 執行狀態（2026-11-28 追加；上文為開檔時原文，不改）

**🔴 否證（推導路線）｜A／D／C 三路判死；F 生效（殘餘）**

```
真缺口 = N_O38 = M₀/(ħω_ring) = 1.8018823340071709e40（無量綱）
「兩活路線」真身 = 1 判準（樣本外預言）＋ 1 樹扇區路線（K_tree MERA ⟹ 交 M26）
生效六路 A–F：A 死（無身份）｜D 死（sector 盲）｜C 死（sector 盲）｜B→M26｜E→M24｜F 生效
⟹ M₀ 含一個外部輸入；有量綱輸入總數 = 2（引力/真空：M_Pl≡ω_ring；質量：M₀）
```

- 入口：`docs/00`（凍結合約）→ `docs/01`（抄實）→ `docs/02`–`04`（A/D/C）→ `docs/05`（總判）
- 全鏈：`bash scripts/run_chain.sh --run` ⟹ **159 檢查 0 FAIL**（00:25｜01:21｜02:14｜03:12｜04:8｜05:9｜06:9｜07:3｜08:15｜09:43）
- 殘餘：`ZK1`（MERA→M26）｜`ZK2`（M6 B2 scope→register note）｜`ZK3`（F 之外部輸入身份）
  - ⬆ 2026-11-28 第二輪：**ZK1 已判死**（M26 機制級：細化比 `R ≡ B − γ₁(176) = 3.9987256513` ⟹ `d_eff` 0.9998 ⟹ 只給整數深度；實數深度 frac 0.284/0.292 ⟹ `dof≠0`）。殘餘剩 `ZK2`／`ZK3`；重開條件 ① 關閉。見 `docs/06`、`scripts/10`。
  - `M34`（A₅ 破缺源）自述範圍排除 `M₀`／絕對標度 ⟹ 非 MERA，只可引 N-族事實（⚠️ 須附限定）
  - ⬆ **2026-11-28 第三輪（調律者裁示）：`M₀` = `defect anchor`（理論缺陷／未閉合），【非公理】**。缺陷表述：`M₀` 只由質量數據校準（`Σm_n/90 = m_22/2`）⟹ 絕對質量循環。含 `M₀` 之量一律扣 `1 defect anchor`，禁稱「零參數」；引力／真空側不扣。七路 `no-reattack`；重開只兩閘。見 `docs/07`、`scripts/11`。
- 禁區新增：時間錨作第二標度／真空能接駁 `M₀`／7.26% 級矩吻合／結構整數乘子補中

---

## 索引（2026-11-30）

```
verdict = falsified ｜ state = closed ｜ flags = defect-anchor; no-reattack
```

### docs

| 檔 | 內容 |
|:--|:--|
| `docs/00_judgement_freeze.md` | 判準凍結（tol／族／null／判死規則） |
| `docs/01_route_transcription.md` | 路線抄實（T1；兩活真身＝1 判準＋1 樹扇區） |
| `docs/02_route_A_operator_identity.md` | 路 A（無身份） |
| `docs/03_route_D_time_anchor.md` | 路 D（sector 盲） |
| `docs/04_route_C_vacuum_bridge.md` | 路 C（sector 盲） |
| `docs/05_verdict_and_residuals.md` | 總判／扇區定理／殘餘／重開條件 |
| `docs/06_cross_record_absorption.md` | 跨記錄吸收（M26 `ZK1` 判死；M34 限定） |
| `docs/07_defect_anchor_status.md` | `M₀` = **defect anchor**（非 axiom） |
| `docs/08_scripts_manifest.md` | 腳本清冊／產物對應／探針歸檔 |
| `docs/09_residual_attack.md` | 殘留攻堅（R1 恆等式真空性／R2 帳本扇區分解／R3 rank-1） |
| `docs/10_v10_anchor_alignment.md` | v10 錨對齊（「兩針」= 一針；路徑 A −1 defect／B 0-anchor） |
| `docs/11_anchor_number_hardening.md` | 錨數硬化（137^{28.5} = 弱候選）＋ 漂白掃描（缺口 2 處） |
| `docs/12_audit_mutation.md` | 審計器 mutation test（注入 9 缺陷；揪出 3 真盲點並修補） |
| `docs/13_zero_param_gate.md` | 零參數閘（可機檢定義）＋ rank-1 三條可證偽比值 |
| `docs/14_cross_closure_absorption.md` | 跨記錄封口吸收（M25 N6 答／M26 承載 no-go／M2 C17） |
| `docs/15_handoff_ledger_audit.md` | Handoff 賬目審計（出 11／入 11／待承接 0／ping-pong 規則） |
| `docs/16_defect_localization.md` | 缺陷可否再局部化（N_O38／μ 各 0/5600 ⟹ 強負） |
| `docs/17_density_floor_consistency.md` | 密度地板一致性（M8 三點 E 不成線性；m=(6,20,31)） |
| `docs/18_doc_number_provenance.md` | 文檔數字溯源（≥6 位全掃；查出 t_true 漂移＋自我污染盲點） |
| `docs/19_zk4_preregistration.md` | ZK4 預註冊（三條 M₀-無關比值、誤差 1.8e−6、判死門檻 1e−3） |
| `docs/20_short_number_gate.md` | 短數字閘（3–5 位近似命中偵測；揭 docs/10 解析 null 算術錯） |
| `docs/21_a3_null_robustness.md` | A3 null 敏感度（半整數網格／可達性；p = 4.5–6.9%，MC 6.18%） |
| `docs/22_handoff_adjudication_1215.md` | 入向裁定（M55 (a)(b)／M59 收訖；μ ≡ M₀/M_Pl；容量差 17.746208 dex） |
| `docs/23_receipts_2026_12_20.md` | 入向回執輪（M62 R1/R2/R4 收訖；閉式 4span²−2 獨立重核；缺口 14.249298 dex；6.3918 與 2.8949 非獨立）|
| `docs/24_inbound_2026_12_21.md` | M1 錨比例請核（判 n=0：H₀ 屬外部標度、M₀ 為 defect anchor）＋ γ₄−γ₈+γ₁₂−γ₁₆+γ₂₀ = 1 精確確認 |

### scripts（L1／L2／L3；`run_chain.sh --run` 全綠）

```
00 重現閘｜01 抄實｜02 A｜03 D｜04 C｜05 dof 純度｜06 判詞｜07 乘子
08 L2 獨立｜09 L3 文件核｜10 跨記錄｜11 定性｜12 類數族｜13 audit-verify｜14 殘留攻堅｜15 v10 對齊
16 錨數硬化｜17 審計 mutation｜18 零參數閘｜19 跨記錄封口｜20 Handoff 賬目｜21 缺陷局部化｜22 密度地板｜23 密度地板 v2｜24 ZK4 預註冊｜25 文檔數字溯源｜26 短數字閘｜27 A3 null 敏感度｜28 入向裁定｜24 ZK4 預註冊｜25 文檔數字溯源｜26 短數字閘｜27 A3 null 敏感度｜28 入向裁定
lib_spectrum.py（共用）｜oneoff/probes_M30/（3 支 doc-only 探針）
```

水位：**334 檢查 0 FAIL**（00–12、14–30 之 pass 合計 325 ＋ 06 之 own_checks 9）；audit 見 `data/13_audit_verify.json`（48 檢查）。合計 **382**。
data 31 份（穩定子集 md5 逐位一致；data/13 審計 meta；data/16、18 語料快照、data/20、28、29、30 隨 register 增長 ⟹ volatile）
logs 31 份 canon｜docs 25 份。


---

## 階段性 closeout（2026-12-04）

```
state = closed｜verdict = falsified｜flags = defect-anchor; no-reattack
水位 334 ＋ audit 48 ＝ 382｜31 支腳本（00–30）｜docs 25｜data 31
重開條件見 01 §29.4（三條）；凍結後只收 register handoff，不主動推導
```
