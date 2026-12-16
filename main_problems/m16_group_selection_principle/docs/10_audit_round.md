# docs/10 — 全鏈審計記錄（2026-11-07）

**觸發**：用戶要求「未審計腳本／未檢查文檔全部審計，確保全鏈一致無漂移」。
**結果**：L1 11/11 ｜ L2 18/18 ｜ L3 56/56 ｜ audit 31/31（FAIL 0）

---

## §1 審計範圍（磁碟實況）

```
scripts/  (15) 00_gap_named_degrees.g ｜ 01_arithmetic_reduction.py ｜ 02_gap_full_scan.g
               02b_chunk_driver.py ｜ 02c_order_counts.g ｜ 03_variants_and_lookelsewhere.py
               04_gap_alternative_principles.g ｜ 05_candidate_principles.py
               06_minimum_cost_principle.py ｜ 07_variational_axiom_attack.py
               08_mf1prime_mf2_attack.py ｜ 09_mf1prime_dissolution.py
               gap_run.sh ｜ gap_setup.sh ｜ run_02_parallel.sh
               審計基建：l2_independent_verify.py ｜ l3_doc_crosscheck.py
                        10_audit_verify.py ｜ 11_l1_reproducibility.py ｜ run_chain.sh
docs/     (9)  01–09（09 = 開放問題權威清單）
data/     全部 run 記錄＋92,570 群掃描原始檔（md5 3dfd5d214f279707fba4390eb42b00e8）
```

## §2 四閘定義與結果

```
L1  scripts/11_l1_reproducibility.py
    每支核心腳本跑兩次，stdout 逐位元組相同、rc=0。
    02 全量掃描例外（~35 min）：以「重生成 md5 ≡ 入庫 md5」作等價證明 —— 本次重跑
    92,570 行、md5 3dfd5d21… 完全一致（11 分片、workers done fail=0）。
    ⟹ 11/11 PASS

L2  scripts/l2_independent_verify.py
    零 import L1、零讀 docs；INPUTS = 鏈常數（B、N_d、L₅、L₄、N_gen、Σγ、⟨W⟩²）＋
    Planck 2018 測量值 ＋ GAP 原始掃描檔（自建 parser）、mpmath dps=40 ＋ 精確 Fraction。
    18 項檢查（含 6 條 identity：3·4·5 = 60 = N_d+B²；γ_3+γ_5 = γ_max = 2γ_4；
    Σd = B²；Σγ = 2(N_d+1)；⟨W⟩²/Σγ = 41/60；Burnside |G| = Σd²）。
    ⟹ 18/18 PASS（內部派生 69 keys）

L3  scripts/l3_doc_crosscheck.py
    期望值只來自 L2；8 份文檔逐 claim 核；細整數一律帶 anchor（R6）；負控制通過。
    ⟹ 56/56 PASS，逐檔命中率 100%（docs/01–08）

audit  scripts/10_audit_verify.py
    ① 腳本集對稱（磁碟 ↔ 宣告；文檔引用全部存在）
    ② 逆向綁定（headline 數字 → producer script 之 log 實際含該值）
    ③ 路徑衛生（scripts 內零 /tmp、.hermes/cache、/var/tmp；GAP 走 data/gap/root）
    ④ 產物綁定（13 個宣告產物全在；無孤兒 log）
    ⑤⑦ 反向數值覆蓋（docs ≥6 位有效數字 → data 池，rel ≤ 1e-3）
    ⑥ driver（run_chain.sh 覆蓋全部核心＋L2/L3/audit，含傳遞覆蓋）
    A8a 舊值掃描 ｜ A10 時序閘 ｜ A12 commit 完整性 ｜ G1 GAP 部署
    ⟹ 31/31 PASS
```

## §3 審計發現之真缺陷（3 項，全部已修）

```
D1【路徑衛生，最嚴重】scripts/gap_run.sh 之 GAPROOT 指向
   /home/wsl/.hermes/cache/scratch/gapdebs/root —— 該目錄 24h 閒置即被 prune。
   實測：本輪審計開始時該目錄**已被清空** ⟹ 00/02/02c/04 四支 GAP 腳本全部不可重現
   （「昨日跑得通」變今日 FileNotFoundError），而所有內容閘仍會照樣綠。
   修：新增 scripts/gap_setup.sh（apt-get download ＋ dpkg-deb -x 到 data/gap/root，
       版本釘 gap 4.14.0-3 / smallgrp 1.5.4-2）；gap_run.sh 改指向記錄內持久位；
       data/gap/ 入 .gitignore（二進位不入庫、可重建）；audit ③ 與 G1 加閘。
   驗：重裝後 GAP 4.14.0 / SmallGrp 1.5.4；全量掃描復現 md5 完全一致。

D2【舊值掃描自我阻擋】docs/06 §「新殘項」與 docs/07 §2.5 之「1/6 = 16.7%」代價
   係 MF1′ 之舊判詞；MF1′ 已於 docs/08 撤回，但原文無標註 ⟹ 讀者會當成活值。
   修：兩處加 append-only 標註（原文不動），指明「已失效，見 docs/08」。

D3【文檔環境段過時】docs/02 §「環境」寫「deb 解包至 scratch」＋「長片 1,705,468 ms」。
   修：append-only 附註（改 data/gap/root；執行時間屬環境量，不入 L2／L3 池）。

另：audit 自身三處誤報已修（①c 跨記錄引用誤判、⑥ 傳遞覆蓋缺 l2/l3 前綴、
    A12a 排除清單漏 L1/L2/L3 輸出）—— 屬審計器 bug，非記錄缺陷，已記錄於此以免後人重踩。
```

## §4 漂移檢查（無漂移）

```
① 掃描數據：92,570 行 / md5 3dfd5d21…（重跑後逐位元組相同）
② 群層統計：17（∏=|G|）｜267（Σ=12）｜1（合取）｜5（去相異）｜586（去非平凡）
            ｜11（DNT={3,4,5}）｜24（DNT ⊇ {3,4,5}）｜5（perfect ≤500）｜13（階 60）
③ 高精度值：docs 內所有 ≥6 位有效數字全部可追溯至 data 池（audit ⑤⑦ PASS）
④ 時序：全部產物 mtime ≥ producer（audit A10 PASS）
⑤ 文檔 claim：56 條全部命中（L3），含 Planck Ω_b / k / z 值與 γ-Δ 精確表
```

## §5 對下游之影響

```
本 O 內：零漂移 ⟹ 無下游需重算（四數全綠即證）
本 O 外（只 handoff，不改他檔 §4.6a）：
  M15  docs/24 L74、final_result L95 之「M16 只開不推」→ 已 handoff（附終態更新）
  M17  README:27、01_problem_record §CQ5「🔴 阻塞（待 M16）」→ 已 handoff（阻塞解除）
  M3   原 R5 handoff 仍有效；補一條 MF2 閉合說明（perfect 非公理）
  上游 O171 三項（OB1–OB3）、基礎層（OB4）→ 版本閘：v11→v10 不推，見 docs/09 §2
```

## §6 重跑方式

```bash
bash scripts/gap_setup.sh      # 一次性（冪等）
bash scripts/run_chain.sh      # L1 → L2 → L3 → audit（約 4 分鐘）
bash scripts/run_chain.sh --heavy   # 另加重跑 92,570 群全量掃描（~35 分鐘）
```

---

## 附註（append-only，2026-11-30）：第二輪重跑 ＋ 新增兩支腳本

```
L1 13/13（新增 scripts/12_m18_faithfulness_adjudication.py、13_m3_sigma_convention.py）
L2 18/18 ｜ L3 64/64（docs/12 之 σ 慣例 8 條 claim 入 L3）｜ audit 33/33（FAIL 0）
新閘：A12 改 no-git 版（a 檔案完整／b log 無 NUL／c 每份 docs 被 README-01 提及／
      d 全鏈零 git 依賴）—— 用戶 2026-11-30 明禁任何 git 命令（並行 agent），commit 由用戶執行
driver 補：GAP 側 canonical log（run_00／order_counts／run_04）改由 run_chain.sh 重生成
數字追溯：全 docs 掃描孤兒 0（docs/09 之 H₀ 數值已改引 h = 0.674071，可追溯）
跨記錄引用 10 條：全部有效（0 斷鏈）
```

### 附註（append-only，2026-11-30 第三輪）：closeout 態重跑

```
L1 16/16（GAP 側加 12_gap、14_gap 兩支入雙跑範圍）｜ L2 18/18 ｜ L3 68/68 ｜ audit 33/33（FAIL 0）
新增：scripts/14_m3_non_enumerative_uniqueness.py ＋ 14_gap_m3_uniqueness.g（docs/14）
修：audit ①b 曾報 14_gap 未宣告（宣告清單漏加）→ 已補；L1 GAP 清單同補
```

### 附註（append-only，2026-12-03 第四輪）：八步收尾 ＋ D4 數值缺陷

```
L1 19/19 ｜ L2 18/18 ｜ L3 68/68 ｜ audit 33/33（FAIL 0）
D4（新真缺陷）：docs/16 之 λ₁(N = 16) 抄成 sin²(π/16) = 0.038060（漏 4 因數）
   由 M22 捕獲；正解 0.152240934977 = 2−2cos(π/8)。scripts/16 之 log 一直正確（B1 用 4sin²）
   ⟹ 屬「文檔抄寫」而非計算錯；修法 = append-only 更正 ＋ scripts/16 加 λ 表（含 sin2_only_RETIRED 登記）
本輪無 git（用戶指令）：A12 之 no-git 四閘（檔案完整／無 NUL／docs 被索引／零 git 依賴）全綠
```

### 附註更正（append-only，2026-12-03）：D5 內部碼重複

`docs/09` 之 OC 表出現**重複碼**：`OC10` 兩行（原「置換 vs 線性忠實度」＋新「階 60 非枚舉」）、
`OC11` 兩行（NA-5 行被插兩次）。根因 = 我用 `str.replace` 插新行時未設 `count=1`，而 `| `OC10` |` 在檔內出現兩次 ⟹ 插入兩份。

```
修法：新行改碼 OC12（避開已用之 OC10）；重複之 OC11 行刪一份（內容逐字相同，非刪結論）
驗收：OC1–OC12 各 1 行（機核）；L3 68/68、audit 33/33 重跑全綠
教訓：內部碼插入一律 assert 命中次數 == 1，或以 count=1 定位；插入後即掃重複碼
```

### 附註（append-only，2026-12-03 OB2 輪）

```
L1 20/20（加 scripts/17）｜ L2 18/18 ｜ L3 68/68 ｜ audit 33/33（FAIL 0）
新增真缺陷：A12c 報 docs/17 未被 README／01 以**全檔名**提及（我原先只在 01 寫「docs/17」短式）
   修：README 樹＋01 時序補全檔名 ⟹ 重跑 FAIL 0
注意：docs/16–17 之數值由各自腳本（12/12、17/17）承載，L3 之 L2-key 體系未覆蓋（L3 只覆蓋 docs/01–12 之鏈譜 claim）
```

---

## 附註（append-only，2026-12-03 第五輪）：**D6 日誌雙寫截斷**（系統性缺陷，17 支已修）

```
症狀：scripts/12–25 之 data/run_NN.log 尾行停在「§X 匯總」，缺 PASS/FAIL 摘要行
根因：腳本自身 write_text(DATA/"run_NN.log") 與 chain 之 stdout 重導向**同時寫同一檔**；
      腳本之寫入較後 ⟹ 覆蓋 shell 之內容，而摘要行只 print 到 stdout（未入 OUT/LOG）
影響：日誌不完整（data 與 stdout 不一致 —— 違反「data 須對應完整執行輸出」）；
      判定數值本身無誤（JSON 之 _summary 一直正確）
修法（逐支按其自身變數名）：
      scripts/12–16、17–25：OUT.append(f"PASS={NPASS/NP} FAIL={NFAIL/NF}") 置於 write_text 之前
      scripts/10（LOG/NFAIL）、11（LOG/NPASS）、l2（LOG/nchk）同理
機核：17 支全部 py_compile OK；逐支重跑 exit=0；14 支推導 log 尾行皆 PASS=… FAIL=0
      L1 PASS=28 FAIL=0｜L2 檢查項 18 FAIL=0｜audit 檢查項 34 FAIL=0
教訓：凡「腳本自寫 log ＋ shell 重導向」並存者，摘要行必須**先入緩衝**再寫檔。
```

## 附註（append-only，2026-12-03 第五輪）：**D7 審計器自身計數膨脹**

```
症狀：scripts/10 之 stdout 印 33，而 run_audit.log 印 34（同一次執行）
根因：RES["_summary"] = {"checks": len(RES), …} 先插入 _summary ⟹ 其後 len(RES) 多算自身 1
修法：先 _n = len(RES) 再插入 _summary；三處（stdout／LOG／json）皆用 _n
機核：audit=0；run_audit.log 33｜run_audit_boot.log 33｜audit_verify.json checks=33 ⟹ 三處一致
備註：檢查項內容未變（仍為 33 項），僅計數語義修正
```

## 附註（append-only，2026-12-04 收尾輪）：**D8 docs/09 重複段 ＋ 圍欄黏行**（入向 M31 捕獲）

```
症狀（M31 S10 圍欄掃描回報）：docs/09 第 128 行以「```| `OB11` | …」開頭 —— 表格行黏在 fence 之後
根因（自查）：早前以「字串切片插入」更新 docs/09 之 OB 表，切片邊界落在 §7 code block 之收尾 fence 上
     ⟹ ① 表格行黏上 fence；② 整段 §3–§7 被複製一份（40–132 與 133–222 逐行相同，僅差「版本閘」一行）
影響：文檔結構破損（渲染時表格吞入 code block）；數值與判詞無誤
修法：① 128 行還原為純 fence；② 刪除重複尾段（133–222），OB11 行改插入 §2 表（第 36 行）；③ 全文 222 → 132 行
常設閘（新增，防同類再犯）：audit A13a「``` 圍欄成對」／A13b「無 ```| 黏行」／A13c「無整行重複表列（≥80 字元）」
機核：audit 36/36（FAIL 0）；A13c 於修復前 FAIL（報 docs/09 27 條重複列）、修復後 PASS
教訓：改表格一律用「行級插入」並即時核 fence 計數與重複行，唔可以用切片 offset 拼接。
```

