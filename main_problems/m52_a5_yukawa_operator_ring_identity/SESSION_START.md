# M52 SESSION_START — A₅ 不變量環 → Yukawa 算子全集（只開不推）

<!-- registry
pid:     M52
title:   A₅ 不變量環 → Yukawa 算子全集：紋理 6 條關係之身份（恆等式 vs 擬合）與 v₅ 盲測預言
state:   partial
verdict: partial
flags:   route-a; invariant-ring; texture-identity; blind-window; first-of-kind
owner:   M52
created: 2026-12-13
updated: 2026-12-14
prereq:  M50（不變量環、兩軸紋理、CP 定理）＋ M51 R10（路線 A 後果帳）
source:  調律者 2026-12-13「開M52 在新session繼續」
-->

## §一 狀態

```
📄 registered｜零推導｜scripts/ docs/ data/ logs/ 全空
承接 session 由此開始，第一件事係 §二（建算子全集），唔係任何數值計算
```

## §二 ★ 第一動作：Q1 建 A₅ 不變 Yukawa 算子全集

```
目的：把 M50 之「紋理」由【計數】升為【算子對象】，令 Q2 之「恆等式 vs 擬合」可判
做法：
  ① 取 A₅ 之 irrep 矩陣 ρ_r(g)（r ∈ {1,3,3′,4,5}）—— 由群元素 machine 建（禁抄表）
  ② Yukawa 算子：Y^{ij} ū_i Q_j H（H 為 A₅ 單態），i,j ∈ r；flavon φ ∈ 5（或 {5,3,3′,4}）插入 m 次
  ③ 不變量判準：1 ∈ r ⊗ r ⊗ (flavon)^m ⟹ 用投影算符 P = (1/|G|) Σ_g ρ(g) 抽單態
  ④ 輸出（精確 ℚ(√5)）：每階 m 之算子矩陣、其張成空間維數、及與 M50 紋理空間之關係（⊆／=／⊥）
  ⑤ 回歸錨：M50 R35 之 n_m = 1,1,3,6,12 必須逐階復現（唔中 = 判準或 irrep 錯，停）
禁用：手寫 ansatz；抄 Clebsch 表；用 float
```

## §三 承接紀律（硬）

```text
★ 本 M 之核心係【判身份】，唔係【湊數值】：
   1. Q2 之判準係【符號恆等】（simplify(rel) == 0），唔係「取幾個點都中」
   2. Q3 之 dof 必須由【算子空間維數】算，唔可以由「關係條數」推
   3. Q4 盲窗必須【先寫死】：輸入邊幾個數、預言邊幾個數、容差幾多
   4. 若 Q2 判「擬合」⟹ 即刻收 negative（K5），禁再試 ansatz

★ 禁宣稱「A₅ 已由兩版獨立確認」（Z4）：M50 選群非盲選 ⟹ A₅ 一律寫作【條件性結構假設】
★ M50 檔案【只讀】：跨 O 只經 register（handoff／note）；禁在 M50 目錄寫任何檔
```

## §四 已知陷阱（逐條，全部有前例）

```text
① 佔位閘      `chk(name, True)`／`and True`／恒零式 —— 一律禁（M29/M50 均犯過）
② Q5 語義     `Q5(a,b) = a + b√5`（唔係分數）；要分數用 `Q5(Fr(3,5))`
③ 非正交基    不變型 ∝ Gram，唔係 ∝ 恒等；判準用 ρᵀBρ = B ＋ 非退化
④ 轉置作用    `R5[g][i][j]` 必須係 `R5[g][j][i]`（M50 R39 曾全錯，40/60 元素不過）
⑤ 手算        每個宣稱數字都要機核（M50 R17：a₄(8) 手算 1043 → 真值 1395）
⑥ stem 一致   `NN_slug.py` ↔ `data/NN_slug.json` ↔ `logs/NN_slug.txt` 三 stem 必須相等
⑦ register    冇 `open` 子命令；用 `register`／`status`／`check`／`grep register.jsonl`
⑧ 環境        `terminal` 內 `python3` 係 miniforge（缺 numpy）⟹ 一律 `/usr/bin/python3`
⑨ 閘誤判      `cd` 到 scope 外、或指令含 scope 外絕對路徑（連 `grep`／`ls` 都會被當寫入）
               ⟹ 用絕對 workdir、相對路徑；讀取用 read_file／search_files 而唔係 shell
⑩ 假閉合      「數值相同」≠「已導出」；「比值恰等於 p/q」≠ 證據（Z8）
⑪ ★ log 陷阱  `... | tee logs/NN.txt` 會吞 exit code（`sys.exit(1)` 亦顯示 EXIT=0）
               ⟹ `set -o pipefail` 且 `> logs/NN.txt 2>&1`
⑫ ★ FAIL 留痕 預註冊算術錯／檢查式錯時：`mv logs/NN.txt logs/NN.runN_FROZEN.txt`（data 同）
               再修重跑為正典，doc 立 §更正；禁覆蓋失敗產物
⑬ ★ 錨之紀律  記憶中之文獻值唔係錨（M51 R7–R9 實錄）⟹ 錨只可係（a）恆等式（Ward／對稱性）
               或（b）同一引擎獨立算出之第二條式
⑭ ★ 權重陷阱  外腳各 (1/2)δZ，兩隻 ⟹ 2×(1/2)σ = σ；寫成 2σ 會令總極點差一倍（M51 R7 實錄）
⑮ sympy      結構相等會 false negative（`expr == -rhs`）⟹ 一律 `simplify(a + b) == 0`
```

## §五 環境與精度

```text
解釋器   /usr/bin/python3（3.13.5；sympy 1.13.1、numpy 2.4.6、mpmath 可用）
環境變數 PYTHONDONTWRITEBYTECODE=1；`set -o pipefail`
算術     全域精確（int／Fraction／ℚ(√5)）；浮點只許最終顯示與明示 Monte-Carlo
         A₅ irrep 矩陣用 ℚ(√5) 或 ℚ(ζ₅) 精確表示（禁 float 建群）
時間     完整跑，禁偷步縮水；超時報 blocker 並諗替代路徑，唔准降級
```

## §六 交付格式

```text
每輪：docs/NN_rNN_prereg.md（先凍結判準）→ scripts/NN_rNN_*.py → docs/NN+1_rNN_result.md
      ＋ data/NN_*.json ＋ logs/NN_*.txt
四件套：01_problem_record.md（逐輪索引）｜final_result.md｜README.md｜SESSION_START.md
總帳：docs/ 內 synthesis ledger（逐項 derived-vs-not ＋ 成本 ＋ 狀態）
收案：register.py close --pid M52 --verdict <closed|negative|partial|falsified> --ref <docs 路徑>
閘：每次寫檔前後核 `register.py check`（BLOCK-DRIFT 須 0）

★ 判死一律依 §五 之 K1–K5【凍結】判準，禁事後放寬
★ 任何一輪若觸 K5 ⟹ 即刻收 🔴（negative），唔准「再試一個變體」
```

## §七 與其他 M 之邊界

```text
M50  提供不變量環、紋理、群論表；本 M 只【消費】，**不改其檔**（跨 O 只經 register）
M51  提供路線 A 之後果帳（docs/20）與禁區（IRFP 死、F7 未閉合）—— 本 M 不重推
M14  味標籤／站指派在 𝒜 內不可推導 —— 本 M 唔碰標籤，只碰【值之結構】
M40／M41  容量閘：若本 M 判「關係係擬合」⟹ 併入其容量結論
M33／M36／M38  靜態路線 no-go；本 M 不重推
```

---

## §補記（2026-12-14 承接 session 收案；上文凍結不改）

```text
§一 之「📄 registered｜零推導」已 superseded：本 session 完成 R1 至 R3，
判詞與全部閘數見 final_result.md 與 docs 02、04、06、07；register 已 close verdict=partial。
§四 之陷阱表全部沿用；額外得到三條新陷阱（記於本 session 經驗，未改上文）：
  ① 置換表示之 Sym² 作用約定（x 映射到 ρx 抑或 ρᵀx）與 fixed_space 之約定必須一致，
     否則「對稱軸」會取錯方向（M50 R42 即此）。
  ② 不變算子之矩陣作用取 ρᵀ（抑或 ρ⁻ᵀ）⊗ 同型兩因子，須與評估映射 φ 到 ρφ 對齊；
     混用會令張量作用既非同態亦非反同態（本輪實測 276 條不變性檢查全錯，才發現）。
  ③ 預註冊寫「對全部 (r,f,m) 成立」之閘極易過寬（反通道支撐依 f 與 m）。
```
