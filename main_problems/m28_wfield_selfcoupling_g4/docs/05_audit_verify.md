# M28 docs/05 — audit-verify 報告（全鏈一致性審計）

> 日期：2026-11-30｜範圍：M28 全部腳本（L1／L2／L3／audit）＋全部文檔（docs/01–05、四件套）
> 方法：`idcm-audit-verify`（§0.00 上游身份閘 → §2.4 L2/L3 必跑閘 → §3.1 六項核對 → §4 傳播）
> 四數（第十二輪；內容法修閘 ＋ 半更正偵測）：**L1 322/322｜L2 17/17｜L3 170/170｜audit 65/65**
> 產物：`data/l2_independent_verify.json`、`data/l3_doc_crosscheck.json`、`data/06_audit_verify.json`

---

## §〇 SKIP 清單（硬規則）

```
scripts/06_audit_verify.py        （審計自身：不得遞歸）
scripts/l2_independent_verify.py  （L2：由 driver 另行執行，不入 L1 跑集）
scripts/l3_doc_crosscheck.py      （L3：同上）
scripts/run_chain.sh              （driver：非 .py）
append／寫入工具                  （本 M 無）
```

---

## §一 四數與水位

```
L1 = 322 checks（00 34｜01 21｜02 24｜03 19｜04 19｜05 21｜07 19｜08 15｜09 18｜10 15｜11 14｜12 18｜13 24｜14 25｜15 17｜16 19）—— 全 EXIT 0
    anchor 值：M_thr = 64/41、g₄ = 16/41、m_h = 10.0629631 MeV、a·m_h = −2/(41π)【已作廢（層 C 值）：現行 Layer D，見 docs/01 R2／final_result §十七】
L2 = 17/17（獨立重推導；41 個 DERIVE key、9 條 IDENTITIES 差 < 1e−30）
L3 = 169/169（137 claim × 17 檔 100% 命中；負控制 0 漏網）
audit = 65/65（①–⑥ 六項核對 39 項＋⑦四件套 4＋⑧帳本 2＋⑨版本閘 2＋⑩引用 1＋⑪硬編碼 1＋⑫對帳 1）
兩跑 byte-identical：data/*.json 與 data/run_*.log（sha256 對照）
```

### §1.1 檔案閉合水位

| # | 檔案 | 上次檔案更新 | 本輪閉合 | 已驗範圍 | 狀態 |
|:-:|:--|:--|:--|:--|:--|
| 1 | scripts/00_repro_gate.py | 2026-11-30 07:29 | 2026-11-30 07:4x | 全文（L1 兩跑＋L2 交叉） | ✅ |
| 2 | scripts/01_mdelta_provenance.py | 2026-11-28 16:50 | 2026-11-30 | 全文 | ✅ |
| 3 | scripts/02_amplitude_sigma.py | 2026-11-28 16:20 | 2026-11-30 | 全文 | ✅ |
| 4 | scripts/03_channels.py | 2026-11-28 16:34 | 2026-11-30 | 全文 | ✅ |
| 5 | scripts/04_b2_branch.py | 2026-11-30 07:29 | 2026-11-30 | 全文（新增 D2b 176） | ✅ |
| 6 | scripts/05_final_audit.py | 2026-11-28 16:50 | 2026-11-30 | 全文 | ✅ |
| 7 | docs/01–04 | 2026-11-28 | 2026-11-30 | 全文（L3 命中率 100%） | ✅ |
| 8 | 四件套 | 2026-11-28／30 | 2026-11-30 | 全文 | ✅ |

---

## §二 六項核對（§3.1）

| # | 核對 | 結果 |
|:-:|:--|:--|
| ① | 腳本集對稱（磁碟 ↔ 宣告） | ✅ L1 6 支、L2/L3 各 1、差集空、SKIP 顯式 |
| ② | 逆向綁定（headline → producer） | ✅ 10/10：g₄ 16/41 ←00、λ_C ←00、m_h ←01、M_thr ←02、a·m_h ←02、σ_low ←02、七通道 ←03、Σγ 88 ←04、176 ←04、第一原理重算 ←05 |
| ③ | 路徑衛生 | ✅ 違規 0（掃 6 支；無 /tmp／/var/tmp／快取／/mnt） |
| ④ | 產物綁定 | ✅ 8 product 皆有 producer 且腳本宣告；孤兒 0 |
| ⑤ | inline 幽靈推導 | ✅ 6/6 落碟：λ_B/λ_C、m_h 自洽、Σγ 88、176、t/cosθ 雙路線、y_f 表 |
| ⑥ | driver | ✅ run_chain.sh 覆蓋 L1+L2+L3+audit（9 行）、鎖 3 個線程變數、預設 dry-run |

> ⑤ 之實錄：session 內曾以 `execute_code` 探針算出 `λ_B/λ_C`、`Σγ=88`、`176=4N_d`、`t vs cosθ`
> 等 headline 值；本輪全部升格為落碟腳本（00／04／05），並由 ② 之簽名綁定反向鎖定。

---

## §三 文檔數字審計（L3，唯一期望值來源 = L2）

```
8 檔 × 67 claim，逐檔命中率 100%（01 11/11｜02 12/12｜03 5/5｜04 6/6｜05 11/11｜final 11/11｜README 5/5｜SESSION_START 6/6）
負控制：每 claim 期望值 ×1.01（str claim 末字元改動）必須 FAIL ⟹ 67/67 通過（無零鑑別力 claim）
容差依有效位（≥6 位 1e−4）；負值取絕對值（U+2212 已歸一）
細整數／小比值 claim 全部帶 anchor（錨點窗口）；分數式數值（16/41、2/123、64/41、−2/(41π)）用 L2 `_fractions` 字串模式
```

### §3.1 本輪捉到並修正之漂移（3 項）

| # | 位置 | 內容 | 判定 |
|:-:|:--|:--|:--|
| D-a | `scripts/00` §C chk 標籤 | 「λ_B/λ_C = …（= 61.5/Ω_Λ）」括號誤標 | 斷言值正確、標籤錯 ⟹ 改為「= 123(φ⁴−1)/8 …（≠ 90；Ω_Λ 兩值見 docs/05 §四）」 |
| D-b | `docs/04` §四.2／`01_problem_record` §10.2 | 「176 = 4N_d」原無落碟 producer | 升格：`scripts/04` 加 D2b 實算（18→19 checks）；L2 I9 同步 |
| D-c | L2 自身 I5 | 我原寫「半整數 Σγ = 2N−2」閉式 | **負控制捉到**：實為 2N（奇諧波和 = 0）⟹ 改 I5 右式；差 = 0.0 |

> D-c 係「審計器自身犯錯、由獨立路徑糾正」之實例：若只做同層互檢（拿 docs 對 docs）永遠捉唔到。

---

## §四 符號歧義清算（M31 F1–F3 之獨立核算）

```
F1 16/41 雙對象：g₄ = 24λ_C（耦合）‖ Ω_DM/Ω_Λ = 16/41（份額）
   ⟹ 本 M 只用前者；文檔已註（01_problem_record §十一 B）
F2 Ω_Λ 兩值：
   rational  = 41/60      = 0.6833333…（能量份額，⟨W⟩² = Ω_ΛΣγ = 61.5 之來源）
   algebraic = 4/(φ⁴−1)   = 0.6832816…（場值層，1/λ_B）
   兩者相對差 −7.5747e−5 ⟹ 同一符號兩對象
F3 λ_B/λ_C = 123(φ⁴−1)/8 = 90.0068177310888998734…
   ≠ 90（差 +0.0068）
   ≠ 61.5/Ω_Λ^{rational} = 90（恰整數，L2 C7）
   = 61.5/Ω_Λ^{alg}（恰同值，L2 C6）
Σγ = 88 雙重精確實現：
   90 鏈整數扇區 n = 1..44（γ₁ = 0.004871899480351505）
   88 鏈半整數扇區 n+½, n = 0..43（γ₁ = 0.005095770779492917，−4.3933%）
   ⟹「值 88」不辨約定，辨約定看 γ₁／span
```

---

## §五 入站 handoff 處理（M28 ← M31）

```
入站：1 條（M31，2026-11-28 19:24，2 份 append-only diff D6/D7）
處理：
  D6 → 01_problem_record §十一（append-only，+23 行；含三項附註＋核算指針）
  D7 → SESSION_START §七（append-only，+15 行；同旨）
  另：scripts/00 標籤誤標就地更正（見 §3.1 D-a）
核實：A/B/C 三項皆由 L2（C6／C7／I4／I5／I9）與 scripts/04 重算，非照抄
待承接：0（本輪已回應，register 見 §九）
回送：M28 → M31（note，reply）；M28 → M14（handoff，§48.5 加層級附註）
```

---

## §六 傳播表（本輪變更 → 影響範圍）

| 變更源 | 受影響 | 分類 | 處置 |
|:--|:--|:--|:--|
| scripts/04 加 D2b（176） | docs/04 §四.2；final_result §四；README | 本 M 內 | ✅ 已同步（L3 覆蓋） |
| scripts/00 標籤更正 | docs/05 §3.1 D-a；01 §十一 C | 本 M 內 | ✅ 已同步 |
| L2 I5 閉式更正 | docs/05 §3.1 D-c | 本 M 內（工具層） | ✅ 已同步 |
| M31 D6/D7 附註 | 01 §十一；SESSION_START §七 | 本 M 內 | ✅ 已套用 |
| m_h 層級裁定（13.9505 → 4M₀/√123） | O125（v10.0，樹層表／Π_h／3 通道）；O206 docs/14 line 160；M14 §48.5（v11.0，closed） | 跨主題 | M14 經 register handoff；O125／O206 屬 v10.0 ⟹ 版本閘禁止推送，只在本 M 文檔記錄 |

> 量化：m_h 由 13.9505 → 10.0629631（−27.9%）；σ ∝ m_h⁻² ⟹ 全部絕對截面升 1.9219×；【已作廢（層 C 值）：現行 Layer D，見 docs/01 R2／final_result §十七】
> 通道數 3 → 2；O125 樹層振幅按 1/(4m_n² − m_h²) 之分母變化最大者為 n = 2,3 兩側（−37.87 → +41.06 MeV² 之 |den| 由 178.75 → 85.4，約 2.09×）。

---

## §七 殘留與新開放問題（本主題）

```
P4  m_h 層級正典（κ = B⁻²／B⁻⁴／λ 反解）.......... 🟡 部分（本 M 採 λ 反解；等 O37 κ 裁定）→ ✅ 已裁決（docs/11：層 C 唯一自洽）
P5  扇區 → 物理角色指派（B2 §5.5 殘餘）........... 🔴 未證
P6  O125 下游重算（v10.0，版本閘外）.............. 🔴 外部
P7  O37 §7.2「單位制統一 🟢」判讀差異............. 🟡 記錄（本 M 判為兩位勢；不改他 O）→ ✅（docs/11：λ 比 123/64）
P8  h 之非熱丰度來源（凝聚振盪 → h 群）........... 🔴 未證（唯一可令 g₄ 可測之路）
P9  Ω_Λ 兩值（41/60 vs 4/(φ⁴−1)）之正典與換算 ..... 🟡 已定位（差 −7.5747e−5），未裁決 → ✅（docs/11：角色分離）
P10 16/41 雙對象之全域標籤（耦合／份額）........... 🟡 本 M 已標；他 M 由 M31 掃描跟進 → ✅（docs/11：g₄ ≡ Ω_DM/Ω_Λ 恆等式）
```

---

## §八 四件套同步證據

```
state／verdict：四件套皆載 partial（audit ⑦b/⑦c）
README：有「## 結果」節（⑦d）
final_result：verdict = partial ＋ 散射指紋 ＋ P1–P6
01_problem_record：狀態行（原文保留＋closeout 行）＋ §十 結果 ＋ §十一 附註
SESSION_START：registry block（partial）＋ §六 快照 ＋ §七 附註
```

---

## §九 產物

```
scripts/06_audit_verify.py       51/51   data/06_audit_verify.json
scripts/07_sector_twist.py       19/19   data/07_sector_twist.json
scripts/08_p8_population.py      15/15   data/08_p8_population.json
scripts/09_wall_tension.py       18/18   data/09_wall_tension.json
scripts/10_p5_uniqueness.py      15/15   data/10_p5_uniqueness.json
scripts/11_string_tension.py     14/14   data/11_string_tension.json
scripts/12_p11_slip_rate.py      18/18   data/12_p11_slip_rate.json
scripts/13_residual_adjudication.py 24/24 data/13_residual_adjudication.json
scripts/14_layer_rederivation.py    25/25 data/14_layer_rederivation.json
scripts/15_threshold_degeneracy.py  17/17 data/15_threshold_degeneracy.json
scripts/16_ban_audit.py            19/19 data/16_ban_audit.json
scripts/l2_independent_verify.py 17/17   data/l2_independent_verify.json
scripts/l3_doc_crosscheck.py    169/169  data/l3_doc_crosscheck.json
scripts/run_chain.sh（driver，--go）
本報告（docs/05）＋ register：note → M31（reply）、handoff → M14
```

---

## §十 後續兩輪（append-only，2026-12-03）

```
第二輪：P5 扇區角色算子化（scripts/07 19/19）、P8 h 丰度 no-go（scripts/08 15/15）
        → docs/06_residual_p5_p8.md
第三輪：域壁張力 σ 與 M35／M22 入站作答（scripts/09 18/18）
        → docs/07_wall_tension_handoff.md
審計基建同步：DECLARED_L1 6 → 9 支；PRODUCT 8 → 10 個；driver 9 → 11 行；
             L2 新增 14 keys（low44／T_kd／Γ/H／τ／σ_wall…）；L3 新增 21 claims × 2 檔
第三輪四數：L1 190/190｜L2 17/17｜L3 105/105｜audit 51/51

第四輪：P5 唯一性（scripts/10 15/15）→ docs/08_p5_uniqueness.md
第四輪四數：L1 205/205｜L2 17/17｜L3 114/114｜audit 53/53

第五輪：弦張力 μ（scripts/11 14/14）→ docs/09_string_tension.md（回覆 M22 之 T3b）
第五輪四數：L1 219/219｜L2 17/17｜L3 122/122｜audit 55/55

第六輪：P11 相滑率內部解決（scripts/12 18/18）→ docs/10
第六輪四數：L1 237/237｜L2 17/17｜L3 127/127｜audit 57/57

第七輪：殘留終局 P4／P7／P9／P10／P13（scripts/13 24/24）→ docs/11
第七輪四數：L1 261/261｜L2 17/17｜L3 137/137｜audit 59/59

第九輪：層級更正 Layer C → D（scripts/14 25/25）→ docs/12（M35 反修正成立；M22 1 Mpc 單位錯）
第九輪四數：L1 286/286｜L2 17/17｜L3 153/153｜audit 61/61

第十輪：P14 閉環（scripts/15 17/17）→ docs/13（μ² ≡ γ_{N_d/2} = 2 ⟹ m_h = 2m_22；Γ/m_h = 1.594%）
第十輪四數：L1 303/303｜L2 17/17｜L3 161/161｜audit 63/63

第十一輪：禁區審計＋κ 裁定（scripts/16 17/17）→ docs/14（κ ≡ μ² = 2；M₀ 範圍定理）
最終四數：L1 320/320｜L2 17/17｜L3 169/169｜audit 65/65
第十二輪：⑨b 由 mtime 法改【內容法】（舊法隨日曆膨脹，2026-12-20 誤報 1623）；scripts/16 加 §E 半更正偵測（E1/E2）
第十二輪四數：L1 322/322｜L2 17/17｜L3 170/170｜audit 65/65
```
