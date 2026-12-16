# M50 八步審計（第二回，2026-12-13）—— 全 session 推導鏈 ＋ M51 回交承接

> 觸發：調律者貼出八步協議（M50 專用；禁寫本主題外；禁 git）。
> 範圍：**全 session**（R1–R54 ＋ 兩回八步審計）之腳本／文檔／數字／handoff。
> 機具：`scripts/audit_m50.py`（全量重跑）＋ `scripts/58_drift_and_link_audit.py`（本輪新加；數字／斷鏈）。
> 日誌：`logs/audit_8step_run3.txt`｜`logs/audit_8step_run4.txt`｜`logs/58_drift_and_link_audit.txt`。
> 快照：`~/backups/m50_base3_20261213T054504Z`｜`m50_base4_20261213T055607Z`。

---

## ① 腳本歸檔

```
canon 腳本 58 支（01..58）＋ m50lib.py ＋ audit_m50.py = 60 支
逐支核：logs/<script basename>.txt 缺 0｜docrefs（文檔引用）為 0 者 0
本 session 新增之推導／審計腳本全部在 scripts/：
  44–49（R43–R48）｜50–52（R49/R51/R52）｜53–55（R53/R50 倒檔）｜56（R50 資產）｜57（R54）
  ★ 本輪新增 58（③ 數字／斷鏈審計）
每輪皆 prereg ＋ result 成對（docs/84–109），R54 與總判詞見 docs/107–109
```

## ② audit-verify（全量重跑，兩輪）

```
run3（base3）  TOTAL: pass=570 fail=1 checks=571
run4（base4）  TOTAL: pass=573 fail=1 checks=574      ← 加入 script 58（3 gates）
run5（base6）  TOTAL: pass=573 fail=1 checks=574      ← ★ mismatch vs backup = []（58 支逐字一致）
三輪皆：scripts exit!=0 or FAIL>0 = ['03_r2_operator_inventory.py']（永久 Z1 自掃）
```

## ③ 數字無漂移 ＋ 引用斷鏈（新機具 `scripts/58`）

```
引用總數 446｜斷鏈 0（修前 1）｜高精度數字 23 條｜未命中 0（修前 5）
```

### ★ 逮到一個真漂移（顯示層轉錄錯）

```
docs/101_r52_result.md §二：
  原 K1.1「單冪 φ^{−53} = 8.3880e−12」  ⟹ 真值 8.38793520068e−12（5 位 = 8.3879e−12）
  原 K1.2「帶修正 = 8.41778e−12」        ⟹ 真值 8.41767965175e−12（5 位 = 8.41768e-12）
        ★ 8.41778e−12 係 T 本身之值，屬誤抄
  證據：logs/52 之 stdout（mpmath 50 dps）
  ⟹ 已修 docs/101 與 final_result 同段；並於 docs/101 §八 立 append-only 更正
  ⟹ 兩者之 dev（0.354517% / 0.00116446%）自始與真值一致 ⟹ 判詞／結論不變
```

### ★ 逮到一個語義斷鏈

```
docs/95_r48_result.md 原引「05_final_verification.py:22」（裸檔名，帶 scripts／ 前綴）—— 裸路徑，
  在本記錄語境下指向 M50/scripts/（不存在）
  真身：v10 `open_problems_fresh/o86_sm_gr_coupling/scripts/05_final_verification.py`
  ⟹ 已改為完整限定路徑
```

### 機具升級（本輪）

```
① 引用 regex 加 lookbehind (?<![\w./-]) —— 免把已限定路徑再次當裸引用
② 數字比對改為【按有效位數之相對容差】（5 位有效 ⟹ tol 5e−5），
   不再用字串相等 —— 否則 1.688e−3 與 0.001688 會假報漂移
```

## ④ Problem_Register 推送至本主題之 Handoff

```
★ 新 incoming 1 筆：M51 → M50（2026-12-13T12:25:09+08:00）
  內容：F7 已答＝部分（結構導出、係數未導出、K1 觸發）；
        跑動→固定點路線 🔴 死（精確 IRFP 不存在；兩後果被 PDG 1e4 級否證；解集正維 ⟹ K5）；
        ★ T-M51b：M50 之 Yukawa 紋理唔係輻射不變量 ⟹「每扇區 3 參數」只於 matching scale 有效
  對方狀態：closed / negative（80/80 PASS；MT1 仍 🟡 未閉合，屬 M51）
```

## ⑤ 處理 Handoff 並回送（只用 register，不改對方檔）

```
承接落檔：`docs/110_m51_handoff_absorption.md`（三項交付 ＋ 逐項影響 ＋ 範圍界定）
回執：`register.py handoff --pid M50 --target-pid M51`（★ register 之「已回應」語義要求
  回送 handed_off；`note` 不計 —— 已實測確認）
  → 但該筆會令 M51 側顯示「待承接 1」⟹ 隨即以 `withdraw` 收回（純 ack、無義務）
  → 實測：withdraw 亦計「已回應」⟹ M50 仍 待承接 0；M51 回落 待承接 0
  ⟹ 兩側皆乾淨；承接內容以 M50 docs/110 為準，不撤
  ⟹ 不改 M51 任何檔（只動共用 register）
新 outgoing handoff：無
  · IR／跨標度層屬新 pid 範圍，未獲授權開新 M ⟹ 只列為本主題殘留 E（禁擅自開）
```

## ⑥ 交付後再 audit ＋ 下游影響

```
重跑：run4 = 574 checks（573 PASS ＋ 1 FAIL）；**run5（base6）= 574 checks、573 PASS、1 FAIL、
      `mismatch vs backup = []`** ⟹ 58 支 canon 腳本之 stdout／gate／json 與快照逐字一致
下游影響（逐項）：
  R38（3 參數）      ⟹ docs/73 ＋ §附註（matching scale 範圍）
  R40（秩 2／3）     ⟹ docs/77 ＋ §附註（秩 ≠ 可調自由度）
  R45（19 參數）     ⟹ docs/89 ＋ §附註（同）
  README 未推導行    ⟹ 「F7 阻塞」改為「F7 部分答 ＋ 路線死 ＋ 層三仍為輸入」
  M50 數值           ⟹ 無一項重算（M50 從未做跨標度外推；此點由 docs/03 §F7 之「未解不填數」保證）
```

## ⑦ 四件套同步

```
README｜SESSION_START｜01_problem_record｜final_result —— 全部同步至：
  scripts 60（canon 58＋lib＋audit）｜docs 111｜data 58 json（＋2 txt）｜logs 63
  checks 574 ＝ 573 PASS ＋ 1 FAIL
```

## ⑧ 殘留／新開放（含跨系列）

```
🔴 永久 FAIL 1   03_r2_operator_inventory.py 之 Z1 自掃（R19 後結構上不可滿足）
🟡 A  data stem ALIAS 6 項（docs/106 §①；下一 session 勿誤報孤兒 json）
     ★ R56 已清零（docs/114）：改名 9 名、引用 25 處、閘反轉為「stem 全對齊」
🟡 B  R50 之「27 bit 原始和含重疊」，去重後相異值 12（已註）
🟢 C  R53 之 P? 34 條已於 R54 全裁 ⟹ **已清空**
🟡 D  M51 之 MT1（極點裝配／錨之自校；需獨立鏈 QED β_e 或複純量版本）—— 屬 M51
🟡 E  ★ 新開放（本輪新增）：跨標度／IR 層 —— M50 全部結論皆在 matching scale；
      M51 已證紋理非 1-loop 不變 ⟹ 若日後要 IR 外推，須另開 pid（建議 M52），
      未獲授權前【不開、不在 M50 內寄生】
🟡 F  跨系列：v10 側之「算子身份」審計已定稿（docs/109），無待辦；
      v11 側 M51 已 closed；本主題無其他 incoming
```

## §九 教訓（R55 後補記；可推廣）

```
★ 審計閘之謂詞形態：自訂閘若把「允許集合」寫成【字面枚舉】（例 `base[:2] in {47..56}`），
  每次新增腳本都會假報 FAIL —— 實測：R55 加 scripts/59 後，49 之 C1.1 即 FAIL（而 123 屬合法）。
  ⟹ 改為【意圖謂詞】（`int(base[:2]) >= 47` ＝「R46 之後之審計域」），並於註釋寫回原判準之實質內容
  ⟹ 通則：閘要斷言【不變量】，唔係斷言【當前檔案清單】；範圍切割用【階段界】而非【固定檔號】；
     掃描時注意四件套檔名會被數字前綴 regex 誤收（`01_problem_record.md` → docs/01）
★ 同類：docs/106 §③ 之「推導域 docs ≤89」係階段界（R46 起為審計域）——正確形態。
```

## §判詞

```
八步全部真跑。本輪撈到並修正：
  真漂移 1（docs/101 兩處基值誤抄／誤舍入）＋ 語義斷鏈 1（v10 路徑未限定）
  ＋ 承接 1（M51 回交）＋ 下游範圍註 3（R38／R40／R45）＋ 文檔更正 1（README 未推導行）
機具升級 1（script 58：斷鏈 ＋ 有效位數容差數字核）
水位：574 checks ＝ 573 PASS ＋ 1 FAIL（永久 Z1）｜docs 111｜data 58｜logs 62｜canon 58
```

## §十一 附註（2026-12-14 晚；append-only）

```
★ §⑧ 殘留 D 之結局：我於 23:08 發出 MT1 移交（docs/115），其後核對方【當日】log 才知
  M51 已於 21:37（R18）以 N_f = 3 收口 MT1（β_y=(3+2N_f/3)y³/16π²，N_f=3 ⟹ β=5＝錨值），
  並判定 R7 之 π=−2/3 本身係錯（應 +2/3）⟹ 我嘅移交 stale，已 withdraw（保留事件史）。
  R19（23:02）再定 N_f = N_c ⟹ 夸克 β=5、輕子 11/3 ⟹ 錨值 5 係【夸克常數】。
  M50 側補上 N_f 之結構指派（紋理秩 2／3 ⟹ 非普適 ⟹ N_f = N_c = 3）—— 見 docs/116 §三。
⟹ 殘留 D 由「屬 M51、未閉」改為【✅ 已閉（M51 R18／R19）】；
  §⑧ 之「🟡 D」一項現已清空，M50 待承接仍 0。
★ 教訓（新增）：移交任何殘留前，必先讀對方【當日】log／status，不可只引自己上一輪之轉述。
★ 殘留 E 之結局：已開 M53（只開不推，handoff M50→M53）—— 見 docs/111 §⑧ 之補註。
```
## §十三 八步收尾第三回（2026-12-15；只列機核結果，不重複判詞）

```
① 腳本歸檔：canon 62 支（新增 61 文檔覆蓋審計、62 R58 機核）；清冊 docs/79 補列 42–62
   （§五 更新節，原 §二 41 列不動）；無 oneoff／probes 殘留（本記錄從無該目錄）
② audit-verify：新增 scripts/61_audit_doc_coverage.py（C1–C7 七閘）—— 補足舊審計器
   只重跑不算文檔覆蓋之盲區；首跑 3 FAIL（C1 缺自身、C6 水位、C7 自身 json）
   ⟹ 逐項修後 7/7 PASS
③ 數字／斷鏈：scripts/58 → 引用 466、斷鏈 0、stem 未對齊 0、高精度 34 未命中 0
   ★ 孤兒 json 一枚（58_drift_and_link_audit.json）⟹ 已在 docs/79 §五 清冊行落產物名（C3 命中該行）
④ register inbound：M50 收件 6 條（M51 ×4、M52 ×1、M51 轉述 ×1）；待承接 1
   ＝ M52 2026-12-14T01:16（R42 軸向更正，實質要求）
⑤ 處理：R58 獨立機核 16/16 PASS（docs/117）；回執 M52（主）＋ M51（其 docs/23 同含該句）
   ⟹ 待承接 0
⑥ 交付後影響：R42 §一①② 之秩／p／預言差【死】；R40 §五 參數觀測法【死】；
   CP 定理、v₅ 分支、R35–R37 一般 φ【不動】；下游 6 處 append-only 更正
⑦ 四件套：checks 608（607 PASS ＋ 1 FAIL）／docs 117／data 62／logs 62（canon）已同步（C6 機核）
   ★ run14（base14）＝ mismatch vs backup = [] ⟹ 62 支 canon ＋ 2 支審計閘逐字可重現
⑧ 殘留見 01_problem_record §十三
★ 本輪零 git。
```
