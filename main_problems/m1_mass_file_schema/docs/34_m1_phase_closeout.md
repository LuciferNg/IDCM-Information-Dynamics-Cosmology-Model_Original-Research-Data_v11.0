# 34 — M1 階段收口報告（2026-12-21）

**主題**：`v11.0/M1` 質量檔案 schema（格式層）
**狀態**：**階段收口**；核心交付全部落地，殘留僅餘可選項
**register**：`v11.0/M1` partial（owner M31）

---

## 一、交付物清單

```
文檔    docs/01 … docs/34（34 份）
數據    data/01 … data/40（40 份 json/表）
腳本    正典 16 支（scripts/00…15）＋ harness 4（l1_/l2_/l3_/audit_chain）＋ run_chain.sh
        一次性探針 17 支（scripts/oneoff/，不計入 L1 glob）
備份    backups/（各支 pre-patch .bak）
```

## 二、認證基線（最後一次全綠）

```
L1 16/16（基線 2026-12-03 20:43:21，scripts/00–15 mtime 全早於此 ⟹ 仍有效）
L2 10/10｜L3 57/57｜audit 12/12｜docs↔data 207/207｜trace 0 孤兒｜水位 files=144
oneoff：nq_window 15/15｜nq_window_r7d 11/11｜m0_sensitivity 6/6｜realize_mass 30/30
        kstar_existence 9/9｜kstar_curve_total_support 6/6｜min_slots_exact 8/8
        resolution_null_test 4/4｜light_sector_nogo 5/5｜light_multislot_exact 7/7
        tau_min_slots_deficit 4/4｜zero_residual_nogo 6/6｜kernel_galois_structure 12/12
        kernel_explicit_basis 7/7｜kernel_basis_closed_form 5/5｜f0_f1_crosscheck 4/4
        watermark（水位工具）
```

## 三、已閉之殘留（R3 → R7）

| 系列 | 內容 | 出處 |
|:--|:--|:--|
| R3／R4／R5／R6 | 早期輪次（單模窗、殘留攻堅、容量界） | `docs/15`–`docs/20` |
| R7-a／b／c／d | 容量窗（後撤回範圍錯）、支撐下界、`k*` 存在性 | `docs/20`–`docs/23` |
| R7′-d | 顯式分解存在性（b 2 檔、t 69 檔 tight） | `docs/22` |
| R7″-a／b | `k*(ε)` 與簡併度（1／7／4285／513，雙方法互證） | `docs/23` |
| R7‴-a／b | `k*(ε)` 曲線、多檔最小總支撐 | `docs/24` |
| R7⁗-a／b | 最小槽數（虧量法）、`s` 分辨極限（null test 判巧合） | `docs/25`、`docs/28` |
| R7⁵-a／b | `s` 觸底不再降、輕區多槽精度 | `docs/26`、`docs/27` |
| R7⁶-a／b | `d` 之最少槽 = 4、`u` 之 F1 域消解 | `docs/27` |
| R7⁷-a | 零殘差不可能（`M∩ℚ = ℤ`） | `docs/29` |
| R7⁸-a／b | 核非 Galois 生成（維度必然）、值／槽 = 4 唯一 | `docs/30` |
| R7⁹-a | 核之顯式基 = `{y^kΦ}` | `docs/31` |
| R7¹⁰-a／b | 槽數閉式、`k=24` 邊界機制 | `docs/32` |
| 交叉核 | F0／F1 三節相容（各加限定） | `docs/33` |

## 四、六條結構陳述（本 M 之可引用成果）

```
① 鏡像    γ_n + γ_{44−n} = 4                    （docs/28）
② 對偶    λ_max(k) = γ₄₄ + Σ_{j<k} γ_{44−j}，λ_max(44) = 90 = Σγ   （`data/40_lambda_max_dual.json`，k=1…44 全等；`scripts/oneoff/lambda_max_dual.py`）
③ 零殘差  M∩ℚ = ℤ：整數重數下可精確命中之有理值只有整數   （docs/29）
④ 冗餘    純核 24（44 模落 20 維 ℚ(α)）＋ 有理方向 1 = rank 25   （docs/30）
⑤ 分層    7 個 Galois 軌道（按 v₂(n) 與 11|n），跡 {40,20,9,11,4,2,4}，Σ=90   （docs/30）
⑥ 閉式    核基 {y^kΦ}：v_k = 0／2^{k/2}，Σc = 2^{k−1} + v_k/2   （docs/31、docs/32）
```

## 五、格式層結論（判別力）

```
F0（純二值）可表示集 {μ, s, τ, c}；唯一者僅 μ
輕區 e（11.151336 %）、u（1.266205 %）之 F0 精度上限（完全枚舉）
d 可 F0 四槽達 3.377212e−04
多檔槽數：c 12／τ 16／b 38／t 1547 於 ε=1e−3 與 1e−6 皆等於下界 ⌈t/4⌉（tight）
F0/F1 分工：F0 = 結構載體（ε>0 不可免）；F1 = 精度補丁（σ 不含譜資訊）
⟹ 「用質量值識別粒子」在格式層不可能（docs/03 §5 之結論維持，現有代數層依據）
```

## 六、對外發還（本次）

| 對象 | 內容 | 回執狀態 |
|:--|:--|:--|
| **M6** | 六條結構陳述 ＋ 「`Σσγ = 有理目標` 之 exact 宣稱」過濾器 | 已發 |
| **M8** | 同上 ＋ 錨 `M₀` 不影響 no-go（零殘差只可經 F1 之 σ） | 已發 |
| **M5** | 對偶 `λ_max` 形 ＋ 虧量法降維 ＋ 請以其重算四模界 | 已發 |
| **M19** | `k*(ε)` 全曲線 ＋ 槽數 tight 更新（`τ=17` 撤回）＋ 輕區上限 | 已發 |

## 七、殘留（可選，皆非阻塞）

| 碼 | 內容 | 建議 |
|:--|:--|:--|
| R7⁹-b | 7 軌道跡作分層壓縮（實用化） | 設計判斷，暫不採 |
| R7¹¹-a | F1 之結構含量量化（`S ≠ ∅` vs `S = ∅`） | 下輪可做 |
| — | `docs/03 §5` 之判別力結論可加代數依據註 | 可選 |

## 八、閘（收口時）

```
L1 16/16｜L2 10/10｜L3 57/57｜audit 12/12｜docs↔data 207/207｜trace 0 孤兒｜水位 files=146
git status（m1 目錄）= 0
```

綁定：本報告之數據依據 `data/40_lambda_max_dual.json`（對偶 `λ_max`）、`data/39_f0_f1_crosscheck.json`（交叉核）。
