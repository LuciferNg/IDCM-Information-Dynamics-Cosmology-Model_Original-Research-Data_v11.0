# M56 · 基準 v2（2026-12-31）—— 機械收項 ＋ 42 項新增分類

> 由 `scripts/22_baseline_v2.py` 生成（CLI-only 讀 register；`scripts/21_probe_v2.py` 取 18 項 final_result 首段）。
> v2 收項規則：`state ∈ {open, partial}` ∪ `{registered ∧ verdict≠空}`；排除 closed/merged/retracted。

## §1 由 v1 → v2

```text
v1 = 226（12-15）：現況仍 live 215／已 closed 11
v1 live 類別：{'X': 16, 'S': 129, 'A2': 37, 'B': 3, 'D': 11, 'A': 17, 'U': 1, 'I': 1}
新增 live（v1 未收）= 18；registered-with-verdict = 24
v2 = 215 ＋ 18 ＋ 24 = 257
v2 類別：{'X': 22, 'S': 148, 'A2': 34, 'B': 4, 'D': 11, 'A': 36, 'U': 0, 'I': 1, 'H': 1}
```

## §2 v1 中已 closed 者（11）

```text
O11/rms-smoothing-angle O117 O14 O15 O21 O22 O225 O23 O24 O25 O78
```

## §3 新增 live 18 項（分類＝讀 final_result 首段；置信明標）

| pid | 態 | 置信 | 判據 |
|:--|:--|:--|:--|
| `O121/recurrence` | S | 低 | 44 模準週期譜容差 ε 最優復現時間（精確復現=∞ 已判） |
| `O144/P4` | S | 低 | 連結層：強子譜多模複合＋跨尺度投影算子 |
| `O172` | S | 低 | v_SM 機制詮釋攻堅；殘餘全移交上游 |
| `O261` | S | 中 | τ 天花板 0.01334/0.00238 vs 0.054；池缺口 1855×／193× |
| `O263` | S | 中 | 傳播三算子已立；三主判詞負；κ 三分岔未定 |
| `O264` | S | 中 | Γ_cond 無動力學來源（bounce/有限溫/主方程三封）；粒度 Γ_ℓ=4^−ℓ |
| `O265` | S | 低 | 模態激發／衰減率（Fermi golden rule 離散版）；partial |
| `O267` | S | 中 | 結構紅化 dβ/dℓ=88/21；動力學定義橋未推；觀測層混合 3.5σ 張力 |
| `O74` | S | 中 | 兩項目標一成一敗：ω_cmb 因子已推；θ*=θ_site×7/48 之分子 7=L₄ 仍屬 O73 輸入 |
| `O79` | S | 中 | 預言性分類已閉合；A1 待上游重算 |
| `O82` | S | 中 | 字典層✅/推導層🔴（12-19）；R5a-d 不可作證 |
| `O89` | X | 高 | register verdict=falsified（開放） |
| `O91` | B | 低 | S8 幾何面閉合；σ₈ 絕對歸一化需恰好一個外部輸入（等同 A_s） |
| `P16` | S | 低 | 反應網絡與速率方程層（Γ_ab(T) 生成元）partial |
| `P17` | S | 中 | ℓ-傳輸核 L2 判負；K≡δ⟹缺口重定位 O83/A6＋O256 |
| `P18` | S | 低 | 凝聚與相變動力學（Γ_cond(ℓ) 事件率）partial |
| `P19` | S | 低 | 場運動方程與缺陷動力學（EOM＋衰減率）partial |
| `P20` | S | 低 | 結構形成與非線性演化（紅化／β 斜率機制）partial |

## §3b GN1 原文核後改判（第七輪，docs/17 §1）

| pid | 原態 | 新態 | 判據 |
|:--|:--|:--|:--|
| `O17` | A2 | **S** | 🟡 部分閉合：M_B 🟢 0.10%；Maser 經驗錨 🔴 撤回；Phillips α 65.5σ 排除／β 3.87σ，無替補 |
| `O129` | A2 | **S** | 🟡 交回重驗完成：σ_sync=算子非 dip；dip 🔴 撤回；算子歸屬 O100/O133/O128（有主） |
| `O141` | A2 | **S** | 🟡 分析完成：7/11 數據源偏好；殘留 LRG1 −3.05σ、Lyα DH/rd +11.4σ |
| `P15` | U | **H** | 無 01_problem_record／final_result／結論句；13 docs 屬早期推導 atlas（存檔型） |

## §4 registered-with-verdict 24 項（機械判）

| pid | 態 | 判據 |
|:--|:--|:--|
| `O222/G2a` | X | verdict=negative（已死） |
| `O222/G2b` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/K2` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/K4` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/K5add` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/K7` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/M1` | X | verdict=negative（已死） |
| `O222/M2` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/M3` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/M4` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/M5` | X | verdict=negative（已死） |
| `O222/M6` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/M7` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/N1` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/N2` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/N2c` | X | verdict=negative（已死） |
| `O222/Q5a` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O222/Q5b` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O237/EP` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O242/Q1` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O242/Q2` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O242/Q3` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O242/Q4` | A | verdict=closed 而 state=registered（帳務·滯後） |
| `O260` | X | verdict=negative（已死） |

## §5 邊界

```text
① v2 之 18 項分類係【首段讀】—— 未做 docs/10 級原文逐句覆核（置信 中/低）
② v2 只重取收項與分類；DAG 已於 GN15 重算（docs/17 §4）；R／GL4 未重算（仍引 v1）
③ v2 之 regv 24 項係 v1 規則盲點所致（state=registered 而已有 verdict）
④ GN1 改判 4 項（docs/17 §1）：O17 O129 O141 A2→S；P15 U→H（存檔型）
