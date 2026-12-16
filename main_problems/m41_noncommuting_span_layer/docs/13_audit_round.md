# M41 docs/13 — 全鏈審計輪（六項核對 ＋ 反向數值覆蓋 ＋ 四件套閘）｜`scripts/15` 14/14 PASS

> 審計器：`scripts/15_audit.py`（本檔為其判詞）｜log `logs/15.txt`｜JSON `data/15_audit.json`
> 範圍：只讀本記錄；零外部讀寫；零 git。時序：全部計算腳本先重跑（L1 112/112），再跑審計。

---

## §一 方法（對應 `idcm-audit-verify`）

```
A1 腳本集對稱      scripts/*.py 編號連續、無孤兒
A2 逆向綁定        headline 數字逐個對 data（相對 5e−4）
A3 路徑衛生        /tmp、cache、scratch 命中 = 0（豁免審計器自身：須呼叫 problem_register）
A4 產物綁定        data JSON 有 producer；script 宣告輸檔存在；data == logs == 計算腳本數
A5 driver          run_chain.sh 之 run 集 ⊇ 計算腳本；OMP 鎖線；審計掛尾閘
A6 反向數值覆蓋    docs 4+ 位小數 → data/logs 池（0.5% 容差；跨記錄 ALLOW 逐條附理由）
A7 四件套          README ≤ 60 行；final_result 零歷史（A13）；state 行一致
A8 水位            data n_pass 合計 == 四件套宣稱；四數 == 磁碟
A9 register        入站待承接 == 0
```

## §二 首跑結果（5/14 PASS）與七項發現

| # | 閘 | 發現 | 性質 |
|:-:|:--|:--|:--|
| F1 | A5 | `scripts/run_chain.sh` **不存在** ⟹ 14 支腳本零覆蓋閘（§3.1 ⑥ 陷阱：driver 缺 ⟹ 審計無鑑別力）| 🔴 真缺口 |
| F2 | A4 | 審計器自身之 `15_audit.json` 被當「宣告未落地」（自傷）；data/logs/腳本數比較未排除審計器 | 🟡 閘設計 |
| F3 | A3 | 15 命中：14 個係 docstring 內 `~`（近似號）誤判 ＋ 審計器自身之外部 register 路徑 | 🟡 閘設計 |
| F4 | A6 | 15 個 UNTRACEABLE：①千分位 `4,499.391` 被抽成 `499.391` ②`docs/00 §四` 之 PDG 質量／σ **只活喺文檔**（真無痕）| 🔴 1 項真缺口（輸入未落地）|
| F5 | A7a | README 75 行 > 60（§0 上限）| 🟡 格式 |
| F6 | A7b | `final_result` 含日期戳 ＋「已由 scripts/10 更正」⟹ 違 A13 零歷史 | 🟡 規範 |
| F7 | A8 | data 合計 112/112 而文檔仍寫 109/109（新增 16 後水位未同步）| 🟡 漂移 |
| F8 | A9 | 入站多 1 條：M40 2026-12-10T02:24 ACK（採納 max 不相加）| 🟢 待回執 |

## §三 修正（全部落本記錄內）

```
F1 → 新增 scripts/run_chain.sh（RUN=1 全鏈；run <script> <log>；OMP／BLAS 鎖 1 線程；
      RESULT 缺失即 FAIL；尾閘 15_audit.py）＋ dry-run 預設
F2 → 15_audit.py：A4 排除審計器自身之 15_audit.json／15.txt；A4b 改比「計算腳本」數
F3 → 15_audit.py：A3 移除 `~`（近似號誤判）；豁免審計器自身（須呼叫 problem_register）
F4 → 新增 scripts/16_inputs_exposure.py（3/3）：docs/00 §四 之 mass／σ 原文、9 目標比、3σ 窗
      暴露成 data/16_inputs.json，並斷言 == data/06 T／eps3sigma（1e−9）⟹ 輸入有 producer
      另：A6 regex 先剝千分位，並收緊為 4+ 位小數（3 位顯示值不入閘）
F5 → README 重寫至 52 行（保留判詞／入口／覆蓋／發還）
F6 → final_result 重寫為零歷史（去日期戳、去「更正」敘事、去附錄索引；只存結果）
F7 → 四件套水位統一為 112/112（L1）＋ 14/14（審計）
F8 → docs/12 §二·4 補 M40 回覆（max，不相加）；register handoff 回執
```

## §四 重跑後（`scripts/15` 14/14 PASS）

```
A1 ✅ 編號 01–16 連續（16 支；lib 2）        A2 ✅ 10 headline 值 ＋ R7 近隙 ＋ 凍結 sha
A3 ✅ 0 命中（豁免審計器自身 1 支）           A4 ✅ 16 JSON 全有 producer；0 缺檔
A5 ✅ run 集 ⊇ 15 計算腳本；OMP ✅；尾閘 ✅   A6 ✅ 68 token，UNTRACEABLE 0，ALLOW 6（逐條附理由）
A7 ✅ README 52 行；final_result 零歷史；state 三份一致（SESSION_START 為快照不載 state）
A8 ✅ data 112/112 == 宣稱 112/112           A9 ✅ 待承接 0
```

## §五 殘留（本主題未推完）

```
P-M41  🔴 交調律者：質量比升【外部輸入公設】之裁決（非可計算判定，不得自行裁決）
T1 兩讀法  🟡 R-a（任何 0 模即死）／R-b（零模 = 平移模，取正譜）並報；兩讀法終判相同，
             惟「譜商等價」缺 canonical 判準 ⟹ 若日後要單一裁定，須先定義等價類（跨 O）
R7 機制   🔴 已判非結構（squarefree ⟹ 譜簡單 ⟹ 無交換對稱）；近隙 2.673e−18 之算術來源
             未解釋（root-separation 定量），零影響，不作開放問題
lin 控制組 🟡 F1c／F2c 之 span 不可證（κ ≳ 1e29）；已判「不可證」而非「大」
加權詞界  🟡 只掃長度 ≤4（1,552 個）；≥5 未掃（混 grading 者已由 T2 封，單 grading 長詞與 F1b 同型）
176 環    ⚪ 引 M38「176 加倍 ≡ 88 譜、不增比值集」（跨記錄，本方未獨立重算）
```

## §六 新開放問題（本輪新開，全部非本主題可獨力關閉）

```
N1  譜商等價之 canonical 判準（T1 兩讀法之單一化）        → 需跨 O（載體／譜分類）裁定
N2  加權詞長度 5–7 之枚舉成本界（若 ≤ 3×10⁶ 可全掃）      → 本 M 可選，非判詞所需
N3  質量比公設化之落點（版本層 vs 框架層）                → 調律者（P-M41）
N4  R7 近隙之 root-separation 定量（純數學，零物理影響）  → 可交數論向 O
```
---

## §七 追加（append-only，2026-12-10）：§五 之「F1c／F2c span 不可證」已收

```
原殘留：F1c／F2c span 不可證（κ ≳ 1e29）
現況：scripts/17（160 dps，逐特徵對殘差 ≤ 1e−120）已證
      F1c span = 2.45823946224740490660517e36（n_pos 87，nullity 1）
      F2c span = 4.558143548166992913267153e33（n_pos 33，nullity 55）
      兩者 ≥ 3477 ⟹ T1 通過（判詞不變：lin 對照組 ⟹ T2 死）
附帶：ker(D B D) = D⁻¹·ker(B)；F1a／F1b 零模 = 平移模（1e−157）⟹ R-b 讀法 canonical
權威：docs/14_highprec_span.md
```

§五 其餘殘留不變（P-M41 裁決、T1 兩讀法之 canonical 判準、R7 算術來源、加權詞 ≥5）。

---

## §八 追加（append-only，2026-12-10）：§五 之「加權詞 ≥5 未掃」已由定理 C′ 覆蓋

```
原殘留：加權詞只掃長度 ≤4（1,552 個），≥5 未掃
現況：docs/15 定理 C′（scripts/18 5/5）—— E 只依 n 與 L；過 T1 ⟹ L ≥ ln 3,477
      ⟹ 輕子通道一律零態、夸克一律密度，與字長／字母表無關
⟹ 掃更長詞在原理上不可能打開輕子通道；N2 收（可選工作，非殘留）
```

§五 其餘：P-M41（調律者）、T1 兩讀法 canonical 判準（跨 O）、R7 算術來源（純數學）——不變。
