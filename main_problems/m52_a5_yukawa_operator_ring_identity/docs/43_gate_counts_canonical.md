# M52 閘數正典表（2026-12-19 現算）

> 來源：逐支腳本日誌內 `[PASS]`／`[FAIL]` 行之直接計數（`grep -c '^\[PASS\]'`），非預註冊計劃數。
> 用途：本 M 各文檔之「N PASS / M FAIL」凡與本表不符者，以本表為正典；原文保留（append-only），另加 §附註 指向本表。

---

## §一 正典表

| 輪 | 腳本 stem | 日誌 | 現算 PASS | 現算 FAIL | 文檔曾報 | 狀態 |
|:--|:--|:--|--:|--:|:--|:--:|
| R1 | `01_r1_operator_set` | 同 stem | 58 | 3 | 58/3 | ✅ |
| R2 | `02_r2_relation_identity` | 同 stem | 16 | 0 | 16/0 | ✅ |
| R3 | `03_r3_dof_degeneracy` | 同 stem | 13 | 0 | 13/0 | ✅ |
| R4 | `04_r4_crossrep` | 同 stem | **10** | 1 | 9/1 | 🔴 更正 |
| R5 | `05_r5_m3_operators` | 同 stem | 12 | 0 | 12/0 | ✅ |
| R6 | `06_r6_param_audit` | 同 stem | **14** | 2 | 13/2 | 🔴 更正 |
| R6b | `07_r6b_normaliser` | 同 stem | **5** | 0 | 6/0 | 🔴 更正 |
| R7 | `08_r7_equivalence_audit` | `07_r7_…`（別名） | 10 | 2 | 10/2 | ✅ |
| R8 | `09_r8_twoflavon` | `08_r8_…`（別名） | 13 | 2 | 13/2 | ✅ |
| R9 | `10_r9_genericity` | `09_r9_…`（別名） | 9 | 2 | 9/2 | ✅ |
| R10 | `11_r10_threecondensate` | `10_r10_…`（別名） | **10** | 0 | 14/0 | 🔴 更正 |
| R11 | `12_r11_relation_max` | `11_r11_…`（別名） | **9** | 0 | 11/0 | 🔴 更正 |
| R12-A | `12_r12_degree3` | 同 stem | 6 | 0 | 6/0 | ✅ |
| R12-B | `13_r12_lepton` | 同 stem | 10 | 0 | 10/0 | ✅ |
| R13 | `14_r13_lepton_close` | 同 stem | 9 | 2 | 9/2 | ✅ |
| R14 | `15_r14_m4_rank` | 同 stem | **10** | 0 | 12/0 | 🔴 更正 |
| R15 | `16_r15_crossrep_high` | 同 stem | **8** | 0 | 12/0（曾報 9/0） | 🔴 更正 |
| R16 | `17_r16_pmns` | 同 stem | **7** | 1 | 6/1 | 🔴 更正 |
| R17 | `18_r17_crossrep_m4` | 同 stem | 7 | 0 | 7/0 | ✅ |
| R18 | `19_r18_rank_semantics` | 同 stem | 9 | 0 | 9/0 | ✅ |

```text
合計（現算）：PASS = 245｜FAIL = 13｜檢查項 = 258
FAIL 分佈：R1 3（G15a/b 及一項）、R4 1、R6 2、R7 2、R8 2、R9 2、R13 2、R16 1
凍結首跑（不計入）：05 run1、06 run1、11 run1、13 run1、17 run1、19 run1/run2
```

## §二 漂移原因（自查）

```text
① 文檔標頭之「N PASS / M FAIL」係由【預註冊之計劃閘數】抄入，而非腳本輸出之實際行數；
② 部分閘以「PASS ×3」「PASS ×2」形式一行代表多項 ⟹ 計劃數 > 實際 [PASS] 行數；
③ 更正方向：一律以【日誌行數】為正典（可機械重算）；計劃數只可作預註冊紀錄。
④ 影響範圍：**只限計數**。判詞（秩、關係數、維數、CP、dof）全部由閘之內容決定，不因計數漂移而變。
```

## §三 已加 §附註 之文檔

```text
docs/09_r4_result.md（9→10）｜docs/13_r6_result.md（13→14、§R6b 6→5）
docs/21_r10_result.md（14→10）｜docs/23_r11_result.md（11→9）
docs/30_r14_result.md（12→10）｜docs/32_r15_result.md（12→8）
docs/34_r16_result.md（6→7）
```

---

## §四 機器可讀形式（正典，供審計 A9 逐支比對）

```text
01_r1_operator_set          58 PASS / 3 FAIL
02_r2_relation_identity     16 PASS / 0 FAIL
03_r3_dof_degeneracy        13 PASS / 0 FAIL
04_r4_crossrep              10 PASS / 1 FAIL
05_r5_m3_operators          12 PASS / 0 FAIL
06_r6_param_audit           14 PASS / 2 FAIL
07_r6b_normaliser            5 PASS / 0 FAIL
07_r7_equivalence_audit     10 PASS / 2 FAIL
08_r8_twoflavon             13 PASS / 2 FAIL
09_r9_genericity             9 PASS / 2 FAIL
10_r10_threecondensate      10 PASS / 0 FAIL
11_r11_relation_max          9 PASS / 0 FAIL
12_r12_degree3               6 PASS / 0 FAIL
13_r12_lepton               10 PASS / 0 FAIL
14_r13_lepton_close          9 PASS / 2 FAIL
15_r14_m4_rank              10 PASS / 0 FAIL
16_r15_crossrep_high         8 PASS / 0 FAIL
17_r16_pmns                  7 PASS / 1 FAIL
18_r17_crossrep_m4           7 PASS / 0 FAIL
19_r18_rank_semantics        9 PASS / 0 FAIL
合計                        245 PASS / 13 FAIL
```

---

## §十二 R19 追加（2026-12-19；正典 = 日誌現算）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R19（`21_r19_matrix_rank_m34`） | **10** | **3** | 3 FAIL = D4a/D4b（m=4 乘積子空間 η 偵測缺陷）＋ D5（普查含該缺陷格）⟹ 由 R19b 取代 |
| R19b（`22_r19b_m4_product`） | **7** | **0** | m=4 之正本 |

```text
新正典合計：PASS 245 + 10 + 7 = 262｜FAIL 13 + 3 = 16
判詞不受 3 FAIL 影響：m=2／m=3（D1–D3、D6、D7）全部 PASS；m=4 由 R19b 7/0 提供。
```

---

## §十三 R20 追加（2026-12-19；正典 = 日誌現算）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R20（`23_r20_m4_modular`） | **11** | **0** | 三質數模算術；run1 凍結（求值秩誤用矩陣秩） |
| R20b（`24_r20b_m3_xcheck`） | **4** | **0** | 管線對照：m=2/m=3 全表零差 |

```text
新正典合計：PASS 262 + 11 + 4 = 277｜FAIL 16（不變）
另：R20 run1 凍結檔 logs/23…run1_FROZEN.txt（求值秩定義錯，已修）
```

---

## §十四 審計第七跑（2026-12-19）

```text
全鏈 29 支：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）
四支新/重支之重跑閘數：21 = 10/3、22 = 7/0、23 = 11/0、24 = 4/0 —— 全部逐 byte 相同
正典總計：PASS 277｜FAIL 16（16 = 歷史 13 ＋ R19 之 D4a/D4b/D5 三項腳本缺陷，已由 R19b 取代）
```

---

## §十五 R21 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R21（`25_r21_rd_twoflavon`） | **4** | **0** | 明示數值輪（mpmath 40 dps）；Jacobian 秩 10/10 × 4 點 |

```text
正典總計：PASS 281｜FAIL 16
```

---

## §十六 審計第八跑（2026-12-19）

```text
全鏈 30 支：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）；25_r21 重跑 4/0 逐 byte 相同
正典總計：PASS 281｜FAIL 16
```

---

## §十七 R22 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R22（`26_r22_rj_theorem`） | **5** | **2** | 2 FAIL = 假說甲（span{I,nnᵀ}）、假說乙（trace 恆 0）被否證；run1 凍結（圖像基抽樣錯） |

```text
正典總計：PASS 286｜FAIL 18（18 = 歷史 13 ＋ R19 三項腳本缺陷 ＋ R22 兩項假說否證）
★ 注意：R22 之 2 FAIL 係【科學結論】（假說倒），唔係腳本錯 —— 判詞有價值。
```

---

## §十八 審計第九跑（2026-12-19）

```text
全鏈 31 支：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）；26_r22 重跑 5/2 逐 byte 相同
正典總計：PASS 286｜FAIL 18
```

---

## §十九 R23／R23b 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R23（`27_r23_rj_mechanism`） | **4** | **2** | 2 FAIL = 假說 H 否證（科學結論）；M3 屬空過，已標明 |
| R23b（`28_r23b_m0_identity`） | **6** | **0** | ★ M₀ 黃金比閉式 ＋ degree 無關 |

```text
正典總計：PASS 296｜FAIL 20
```

---

## §二十 R24 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R24（`29_r24_closed_forms`） | **5** | **0** | 軸圖像閉式；run1 凍結（G1 標籤寫錯分母集，已修） |

```text
正典總計：PASS 301｜FAIL 20
```

---

## §二十一 審計第十跑（2026-12-19）

```text
全鏈 34 支：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）；29_r24 重跑 5/0 逐 byte 相同
正典總計：PASS 301｜FAIL 20
```

---

## §二十二 R25 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R25（`30_r25_degree_independence`） | **5** | **0** | 軸圖像子空間 degree 無關至 m=5（rref 典範形比對） |

```text
正典總計：PASS 306｜FAIL 20
```

---

## §二十三 R26／R27 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R26（`31_r26_channel_mechanism`） | **6** | **0** | channel 量測；run1 凍結（Sym²3 投影建構錯） |
| R27（`32_r27_theorem`） | **8** | **0** | ★ 特徵標定理；run1 凍結（期望值寫錯） |

```text
正典總計：PASS 320｜FAIL 20
```

---

## §二十四 審計第十一跑（2026-12-19，收口）

```text
全鏈 35 支：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）
正典總計：PASS 320｜FAIL 20
（本輪更正為文檔級：措辭「一零質量」→「一非零質量＋兩零質量」；新增零腳本，故閘數不變）
```

---

## §二十五 正典審計（2026-12-19 22:55，獨佔輪）

```text
37/37 支獨佔重跑：A1–A12 = 12 PASS / 0 FAIL（EXIT=0）
正典閘數不變：PASS 320｜FAIL 20
★ 前四支審計（35／37／37-EXIT143）因併發或異常結束，不計入（docs/44 §十四–§十五）
```

---

## §二十六 R28 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R28（`33_r28_condensate_law`） | **9** | **0** | 凝聚律閉式 ＋ 飽和定理；run1 凍結（兩假設被否證） |

```text
正典總計：PASS 329｜FAIL 20
```

---

## §二十七 R29 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R29（`34_residual_register`） | **10** | **0** | 殘留登記冊 19 項；run1 P8 FAIL（漏 R-F）已補 MD9 |

```text
正典總計：PASS 339｜FAIL 20
```

---

## §二十八 R30 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R30（`35_r30_channels_complete`） | **10** | **0** | 通道完整化；run1 凍結（6×6 投影錯配 ＋ U6 假設否證） |
| R29 重跑（登記冊更新為 20 項） | **10** | **0** | MA2/MA3 併入 MD10/MD11 |

```text
正典總計：PASS 359｜FAIL 20
```

---

## §二十九 R31／R32 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R31（`36_r31_closed_forms_m45`） | **5** | **0** | 五個已刊閉式之成員性＋生成性（m=2..5）；run1 凍結（展平 bug） |
| R32（`37_r32_cross3_exact`） | **5** | **0** | ★ cross×3-環 精確生成元 C₁、C₂；run1 凍結（轉置 bug） |
| R29 重跑（登記冊 21 項） | **10** | **0** | MA1→MD12 |

```text
正典總計：PASS 379｜FAIL 20
```

---

## §三十 R33 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R33（`38_r33_channels_m34`） | **7** | **0** | 逐通道 m=2,3,4；run1 凍結（兩假設否證） |
| R29 重跑（登記冊 22 項） | **10** | **0** | MA3→MD13 |

```text
正典總計：PASS 396｜FAIL 20
```

---

## §三十一 R34 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R34（`39_r34_axis_harmonics`） | **7** | **1** | 3-通道 = 反對稱（物理惰性）；Z5 合成準則未足；run1/run2 凍結 |

```text
正典總計：PASS 403｜FAIL 21
```

---

## §三十二 R35 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R35（`40_r35_condensate_law_degree`） | **8** | **0** | 維數律（任意 degree）；兩模型否證；run1 凍結 |
| R29 重跑（登記冊 25 項） | **10** | **0** | MA5→MD15、MD16 |

```text
正典總計：PASS 411｜FAIL 21
```

---

## §三十三 R36 追加（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R36（`41_r36_rank_law`） | **6** | **0** | ★ 秩律（8 點全中）；R35 E6 之更正 |
| R29 重跑（登記冊 26 項） | **10** | **0** | MA5→MD17 |

```text
正典總計：PASS 417｜FAIL 21
```

---

## §三十四 R38／R39 與基礎警示（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R38（`43_r38_basis_free_rank`） | **5** | **2** | 共軛不變性 ✓；生成對測試異常（源於 A5M 反同態發現） |
| R39（`44_r39_equivariance_test`） | **0** | **4** | 等變方程實作有 bug ⟹ 不結論（docs/63 §七） |

```text
正典總計：PASS 422｜FAIL 27（R38 之 Y2b/Y3、R39 四項全屬【真異常／真未足】，原樣保留）
★ 本輪首要產出係 docs/63 之基礎警示，非新結論。
```

---

## §三十五 R39 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R39（`44_r39_equivariance_test`，run3 正典） | **2** | **2** | Z1/Z3 立（維數與圖像維數全中）；Z2/Z4 之「圖像子空間相同」FAIL ⟹ 顯式矩陣待重抽 |

```text
正典總計：PASS 424｜FAIL 29
```

---

## §三十六 R37 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R37（`42_r37_rank_law_checks`，run3 正典） | **3** | **0** | 三新點 (1,5)/(2,3)/(4,2) 六扇區全中 ⟹ 秩律驗證集 8 → **14** |

```text
正典總計：PASS 427｜FAIL 29
```

---

## §三十七 R40 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R40（`45_r40_reextract_closed_forms`，run3 正典） | **7** | **0** | ★ MA6 完結：M′=(1,−φ²,1)ᵀ(1,φ⁻³,1)；tr 非不變量 |

```text
正典總計：PASS 434｜FAIL 29
```

---

## §三十八 R41 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R41（`46_r41_degree_law`，run3 正典） | **5** | **0** | ★ MA5 完結：m ≤ 8 精確閉式 ＋ 樣本外驗證 ＋ 兩條結構定理 |

```text
正典總計：PASS 439｜FAIL 29
```

---

## §三十九 R42 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R42（`47_r42_channels_mult`，run3 正典） | **7** | **0** | ★ 通道級定理 μ₁+μ₃−μ₄ = n·[m=5]；A₅ ⊂ SO(5) |

```text
正典總計：PASS 446｜FAIL 29
```

```text
★ 逐支閘數（可被審計 A9 直接引用）：
  R36 6 PASS / 0 FAIL｜R37 3 PASS / 0 FAIL｜R38 5 PASS / 2 FAIL｜R39 2 PASS / 2 FAIL｜
  R40 7 PASS / 0 FAIL｜R41 5 PASS / 0 FAIL｜R42 7 PASS / 0 FAIL
```

---

## §四十 R43／R44（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R44（`49_r44_leading_law`，run2 正典） | **5** | **0** | ★ 首項律 a_m=(1+3·5^(m−1))/4、b_m=(1+5^(m−1))/2（m ≤ 12） |
| R43 | 見 docs/70 | — | MA4／MA7③；run1、run2 皆崩潰（見 docs/70 §五） |

```text
逐支閘數追加：R44 5 PASS / 0 FAIL
正典總計（R44 後）：PASS 451｜FAIL 29
```

---

## §四十一 R43 正典（2026-12-19）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R43（`48_r43_degree6`，run4 正典） | **3** | **0** | ★ degree 無關性至 m=6；秩律於 degree 6 成立 |

```text
逐支閘數追加：R43 3 PASS / 0 FAIL
正典總計（R43 ＋ R44 後）：PASS 454｜FAIL 29
```

---

## §四十二 R45 正典（2026-12-20）

| 輪 | PASS | FAIL | 備註 |
|:--|:--:|:--:|:--|
| R45（`50_r45_m50_textures`，run2 正典） | **5** | **0** | ★ 處理 M50 4 條；basis-free 對賬 4 項全同；成員性測試被否證為非 basis-free |

```text
逐支閘數追加：R45 5 PASS / 0 FAIL
正典總計（R45 後）：PASS 459｜FAIL 29
```
