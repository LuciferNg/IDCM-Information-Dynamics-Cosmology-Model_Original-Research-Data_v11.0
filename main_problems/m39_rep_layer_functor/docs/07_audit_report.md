# M39 docs/07 — audit-verify 報告（自寫審計器 scripts/90）

> 判詞：**12/12 PASS、0 FAIL、EXIT 0**（WARN 1）｜ledger（01–08）**63/72**｜可重跑：`scripts/90_audit_verify.py`
> 產物：`data/90_audit_verify.json`、`logs/90.txt`（本支自寫，Tee）｜零 git

---

## 一 判據與結果

| # | 判據 | 結果 | 實測 |
|:--:|:--|:--:|:--|
| A1 | 每支腳本皆在清冊（完整 basename） | ✅ | 10 支，缺 0 |
| A2 | 01–08 各有 data json 與 `logs/NN.txt` | ✅ | 缺 0 |
| A3 | 每個 data json 基名見於 docs ∪ 四件套 | ✅ | 缺 0 |
| A4 | log↔json 一致（[PASS]／[FAIL] 行數 ＋ 匯總 P/T） | ✅ | 8 支全中 |
| A5 | 文檔 `scripts/NN`／`docs/NN`／`data/NN_` 引用全解析 | ✅ | 138 引用、跨記錄 56、斷鏈 0 |
| A6 | 四件套皆有 ledger 63/72 與 `state` 詞 | ✅ | 4/4 |
| A7 | 四件套水位行逐支 = data 實際值 | ✅ | 8 支全中 |
| A8 | 關鍵常數 19 項與 data 一致 | ✅ | 19/19 |
| A9 | 文檔宣稱 12 條 needle 見於機核對應檔 | ✅ | 12/12 |
| A10 | 兄弟 scripts 對本記錄之路徑依賴皆存在 | ✅ | 涉本記錄之兄弟 scripts = **0**（無硬引），斷鏈 0 |
| A11 | 四件套行數上限（README 60／final_result 24／SESSION_START 150／01_problem_record 220） | ✅ | 37／24／105／152 |
| A12 | 圍欄奇偶（每份 md 之 ``` 為偶） | ✅ | 0 奇 |

WARN：`A11b SESSION_START 105 > 60` —— 原快照 60 行屬原文（append-only，不可壓），新節只可壓，故以 WARN 記而不為迎合上限改判據。

## 二 首跑 4 個 FAIL 與根因（原文保留）

```
首跑：8/12 PASS，FAIL = A5／A6／A9／A11
① A5 假斷鏈（6 個：docs/40,45,46,47,48,50）—— 根因在我嘅 regex：
   用 docpool.find() 只取「首次出現」判跨記錄；而 M24 之引用係**列表式跨多行**
   （「M24：docs/51、docs/45…」），續行冇 pid token ⟹ 被當裸引用。
   修法（兩層）：(a) 逐個 finditer 出現位置判、(b) 跨記錄窗口由「同行」放寬到「同段落（空行分隔）」。
   ★ 屬審計器程式錯，**非**文檔斷鏈；判據未放寬（仍要求兄弟目錄真有該檔）。
② A6 四件套缺 `ledger 63/72` 與 `state` 詞 —— 根因：收尾前未同步四件套（真缺口）。
   修法：四份 append 同一「水位與檔案」block（skill ⑦ 之標準做法）。
③ A9 `final_result` 缺 `{0, 64}` —— 根因：二歧定理未寫入 final_result（真缺口）。
   修法：final_result 之 H2 行補「dim Hom_{A₅}(M, X) ∈ {0, 64}」。
④ A11 final_result 41 行 > 24 —— 根因：新建檔寫得太長。修法：壓縮至 24 行（保留狀態行／判詞／
   可引用值／交接／水位 block 五塊），**未改上限**。
```

## 三 數字溯源（doc ↔ data ↔ log 三方）

```
ledger 63/72：01 16/16｜02 13/15｜03 4/5｜04 9/10｜05 5/7｜06 5/5｜07 10/11｜08 1/3
關鍵值抽核（A8，19 項）：Λ²V 3′ 重數 8｜m₄(Sym²) 9｜m₅(Λ³) 45｜m₁(Sym³) 16｜跡 134｜2B 8｜
  cross 98｜diag_Λ² 22｜m₁(V₄) 0｜h11_nat 5｜h21_nat 32｜池 7379｜c36(n2) 36｜c98(n3) 4｜
  dim134 對象 13｜Hom(M,V₄) 0｜Hom(M,triv⁸) 64｜#sign 2｜A₅ 正規子群 [1,60]
文檔抽核（A9，12 條）：README 水位序列、final_result ledger 63/72 與 {0, 64}、
  docs/03 之 h¹¹=5／h²¹=32／h³⁰=11、docs/04 之 18+40+40=98、docs/05 之 {0,64} 與 0/13、
  01_problem_record 之二歧定理與 13 個
```

## 四 誠實標記

```
· 本審計器為本記錄自寫（scripts/90），非外部工具；其判據在跑前寫死於 docstring
· A10 為人工枚舉式掃描（v11 main_problems/*/scripts 全域 grep「m39_rep_layer_functor」／「M39」）：
  命中 0 ⟹ 冇兄弟腳本硬引本記錄路徑；此結論只及 scripts，不及兄弟 docs
· 本審計不核 M24／M37 之內部一致性（屬其自身收尾）；只核本記錄引用之可解析性
· A6／A7 以「字串出現」為準，屬存在性判據，不保證語義正確；語義由 A8／A9 之數值抽核補
· 未改任何判據以令 FAIL 變綠：A5 之修係修**審計器程式錯**；A6／A9／A11 之修係補**真缺口**
```

---

## 五 第四輪後重跑（append-only）

```
新增 scripts/09（N3）後重跑：**12/12 PASS 0 FAIL**（EXIT 0，WARN 1 不變）
ledger 由 63/72（8 支）→ **68/78（9 支）**；本檔 §三 之舊值 63/72 屬當時快照，現值以
data/90_audit_verify.json 為準。清冊 docs/06 已補 09 行；四件套 ledger 已同步。
```

---

## 六 第二次八步（2026-12-04）—— 五件套 ＋ 漂移掃

```
判據變更：四件套 → **五件套**（本輪建 `problem_start.md` 開題卡；用戶第二次點名該檔，依 skill 例外條款建立）。
  A6／A7／A11／A9 全部納入第五份；problem_start.md 行數上限 45（實 41）。
結果：**12/12 PASS 0 FAIL（EXIT 0）**，WARN 1（SESSION_START 118 行 > 60，原快照不可壓）；ledger 68/78。

漂移掃（本輪）：
  ① `docs/08` R1 列：≥7.17 bit → **5.25 bit**（按同構類）
  ② `docs/03` §八 R1 列：同上（狀態表可更新；§3.3b 之 7.17 屬歷史敘述，已有 §3.2 更正註）
  ③ `docs/04` §六 append 更正（7.17 → 5.25）
  ④ `docs/07` §三／§五 之 63/72 屬當時快照，已由 §五 §六 兩處指向現值
  ⑤ 其餘 7.17 出現處（docs/09 預註冊理由、docs/10 說明、final_result 兩值並列、SESSION_START §八）
     皆為「並列／解釋」而非現行值，保留
判詞：無下游需重算（全部屬數字口徑更正；H1 判詞「死於須揀」不變，且已升級為「無自然選擇規則」）
```

---

## 七 第五輪（N2／N5）後重跑（append-only）

```
新增 scripts/10 後重跑：**12/12 PASS 0 FAIL（EXIT 0）**，WARN 1（SESSION_START 131 行 > 60，原快照不可壓）。
ledger 68/78（9 支）→ **71/81（10 支）**；五件套（含 problem_start.md）已同步 71/81。
判據無改；A8 常數增至 26 項、A9 needle 增至 18 條（含 docs/12 之「242 個 W」「0 命中」）。
漂移處理：docs/08 之 N2／N5 條目由「未決／未搜」改為「✅ 是／🟡 族內無解」；其餘數字無變。
```
