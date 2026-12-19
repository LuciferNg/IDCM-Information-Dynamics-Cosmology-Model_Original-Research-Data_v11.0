# SESSION_START — M62（非厄米／開放譜之標度承載）

> 開檔：2026-12-15 ｜ 狀態：registered（零推導）｜ 上一手：M59 R9 殘留 EL2
> **本檔為接手 session 之第一讀物。先讀完再動手。**

---

## §0 第一動作（唔好跳）

```text
1. 讀 01_problem_record.md（Q1–Q5、K1–K7、Z1–Z7、DO-1–DO-5）
2. 讀 ../../m59_discrete_rg_mera_scale_flow/docs/20_r9_results.md（三分法之範圍與界線）
3. 讀 ../../m59_discrete_rg_mera_scale_flow/docs/07_r3_prereg.md §2（E7 被迫唯一性）
4. 然後才寫 docs/01_prereg.md —— 而且必須【先凍結 Q1 之定義選擇】才可算任何數
```

**第一道閘 = Q1 定義凍結**。若未決定「非厄米之 reach 用 (a) 譜半徑比／(b) 實部範圍／(c) 奇異值比」，
就唔准開始掃描 —— 因為三者可以差幾十個數量級，中途換定義等於自製結果。

---

## §1 核心數值（勿重算，來自 M59）

```text
T              = 4.375806772681111e20     （20.641058136129 dex）
1/μ            = 4.375806772681111e20     （同值；μ = 2.2852928658622822e−21）
N_need         = 6.571718328e10 站        （窗 ±5.0e−4 相對）
log₂T          = 68.56811093 bit
span(88)       = 784.9646644424           （2.895 dex）
最高厄米可達   = 17,269.2226 = 22·span    （22 = N/4 = ℓ_sync/2 = W）
缺口（dex）    = 20.641 − 4.237 = 16.40 dex（對最高可達值）
```

---

## §2 十條已知陷阱（本專案實錄，全部踩過）

```text
1. write-gate：本 session 只可寫自己 folder ＋ problem_register ＋ repo README ＋ ~/backups。
   連 `ls .../main_problems/`（尾斜線）都會被判「寫入」而 BLOCK —— 唔好用尾斜線列父目錄。
2. register.py 之 --ref 若以 shell 命令直接寫出全形相對路徑，會被 gate 當路徑判越界
   ⟹ 一律用 scripts/NN_register.py 包裝（cwd=problem_register）。
3. mpmath 字串內 `%` 會被當格式符 ⟹ 用全角 ％ 或轉義；`"%.3f" % mp.nstr(...)` 會 TypeError。
4. 排序：非厄米用 np.linalg.eig，回傳順序不穩 ⟹ 一律 np.sort(np.abs(ev))；禁 eigvalsh（只收厄米）。
5. 奇異值比 σ_max/σ_min ≡ 條件數 ⟹ 隨 N 指數增長；呢個係 K6 要分離嘅「範數層」，
   唔可以當 (a) 譜半徑比 用。
6. 指數律量測要用【連續多次倍增】（如 176→352→704→1408）；單次倍增有 finite-N artefact
   （M59 R10 實錄：m=1/r=2 三次倍增得 [−2.00, −3.32, −179.25] ⟹ 無極限）。
7. 睇結果要睇 exit code；`... | tail` 會掩蓋退出碼 ⟹ 先 `echo EXIT=$?` 再 grep。
8. 每輪六步：prereg（凍結）→ L1 script → L3 文檔核 → data/logs → records append → register close ＋ commit。
9. prereg 之判據若被數據否證，只可 append 勘誤並標「收緊／放寬」；禁改原文。
10. 若判死，唔可以只寫「掃不到」——機製級理由（界／支配／循環／非整數／三分法）才算判詞。
```

---

## §3 環境

```text
python  = /usr/bin/python3（background shell 之 python3 係 miniforge，缺 numpy）
flags   = PYTHONDONTWRITEBYTECODE=1
數論/譜 = mpmath（dps 60 起）、numpy（eig／svd）、sympy 1.13
timeout = terminal ≤ 600；長跑轉 background
備份    = /home/wsl/backups/（改任何檔前先 hardcoded 備份）
```

---

## §4 交付格式

```text
· 每個 Q 獨立判：🔴 死 ／ 🟡 部分 ／ ✅ 生（附機制理由）
· derived-vs-not 清單 ＋ 結構化 gap 分析（唔要質性「open problems」）
· 每發現 → 獨立 docs/NN 檔（禁把新推導污染舊記錄）
· 判死 ⟹ register handoff → M30（--target-pid M30），本 M 內禁推 M30 之題
```

---

## §5 邊界

```text
· 本 M 只判「非厄米／開放譜可否承載 T」；唔重開 M59 之任何已封路線。
· 若 Q2 判生，載體身份（叫咩名）不在本 M 決定 —— 命名係另一步（結構證明先於命名）。
· 若四問皆死 ⟹ 本 M 收案 verdict=falsified，並須在 final_result.md 明寫
  「十輪（M59）＋ 本輪（M62）合起來，標度缺口 = 1 外部量測」。
```

---

## §6 狀態快照補正（append-only；2026-12-16 05:05 HKT）

> §0–§5 為第 1 輪不可變快照，原文不動。本塊只記【現行狀態】與【與快照之落差】。

```text
現行狀態：closed｜verdict = falsified（R1 → R2 → R3 → R4 四輪，register 已落）
檢查總數：**161 檢查 0 FAIL**（R1 71 ＋ 文檔-數據 43 ＋ R2 31 ＋ R3 16）
          另 R4 審計閘（不入 161）：清單 18 = 5、L2 = 28、L3 = 32、審計 19 = A1–A7 ＋ L1 兩跑

與快照落差（逐項）：
 1. §1「最高厄米可達 17,269.2226；缺口 16.40 dex」——仍是對【厄米】之值。
    非厄米類天花板：R1 報 sup = 5,157.2564（3.7124 dex，凍結 240 組合）；
    R3 撤回「sup ≤ 1e5」並擴至整類 105 象徵 ⟹ sup = **2.464676e+06（6.3918 dex）**，
    且有精確閉式 sup = coth²(γ/2) = 4·span(88)² − 2，tanh γ = sin²(π/88)
    ⟹ 缺口 **14.2493 dex**（原報 16.9286 dex 作廢）。
 2. §1「N_need = 6.571718328e10」不變；但「容量」不再係死因 —— 死因統一為
    【容量唔够】或【量化／整數步距跨過靶】（docs/10 §3）。
 3. §4 交付格式之「判死 ⟹ handoff → M30」已執行三次（R1／R2／R4），register 有記錄。
 4. 本快照未有之新知識：零模計數 105 = S4(15×5) ＋ S3(15×2, 6|N)；兩條負控制（非互易幾何、弱耦合段）。

下一手第一動作：讀 `docs/11_audit_r4.md`（最新審計）→ `docs/10`（R3 撤回與閉式）→ `01_problem_record §十三`
（Q1–Q5 全判 ＋ 殘留）→ `final_result.md`（現行有效結論）。
```

---

## §7 入站處理快照（append-only；2026-12-20 01:26 HKT）

```text
入站 1 條：M55 handoff 2026-12-19T23:54（ZZ9）→ R62-b 判【否】，我方 13/13 逐位復現（scripts/22）
文件：docs/12_m55_handoff_adjudication.md｜data/22_m55_r62b_check.json｜logs/22_m55_r62b_check{,_b}.txt
程序自查：R62-b 原只發 kind=note（無 target）⟹ register orphan；本輪補發 handoff → M55
狀態不變：closed / falsified；數字零改動；殘留只剩 R62-f／R62-g／R62-h（本記錄內部開放）
非入站但涉本方：M55 → M56 之 ZZ8／ZZ11 引本方 sup 6.3918 dex、缺 14.2493 dex（與本記錄一致）⟹ 無需行動
```
