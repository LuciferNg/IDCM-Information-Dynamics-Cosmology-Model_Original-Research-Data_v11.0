# M50 第六十輪結果 — R56：ALIAS 清零（殘留 A 閉）

> 執行：`scripts/60_r56_alias_stem_closure.py`（**4 gates PASS、0 FAIL**）。
> 判準凍結於腳本內（R1–R4）；本檔為記錄。
> 數據 `data/60_r56_alias_stem_closure.json`｜日誌 `logs/60_r56_alias_stem_closure.txt`。

---

## §一 判詞

```
殘留 A（data 短名 vs 腳本名不對齊，6 項）【已清零】：
  · data/*.json｜*.txt 之 stem 一律 = scripts/<stem>.py（62 檔全部對齊，未對齊 0）
  · 文檔引用改寫 25 處（6 檔）；舊名（帶 data 前綴）殘留 0
  · ★ 內容零漂移：8 個改名前後之檔 md5 逐一 IDENTICAL（見 §三）
  · 閘已反轉：scripts/58 之 L1.2 由「ALIAS 例外 ≤6」改為「stem 全對齊 = 0」
```

## §二 對照表（舊 → 新）

```
01_content_dof  .json → 01_r1_content_dof  .json
02_anomaly_lattice .json → 02_r2_anomaly_lattice .json
03_operator_inventory .json → 03_r2_operator_inventory .json
53_question_lines .json → 53_r53_dump_question_lines .json
53_question_lines .txt  → 53_r53_dump_question_lines .txt
54_question_refined .json → 54_r53_question_refined .json
55_a_lines .json → 55_r50_dump_a_lines .json
55_a_lines .txt  → 55_r50_dump_a_lines .txt
58_drift_audit .json → 58_drift_and_link_audit .json   ← ★ 順帶清（同類，非原文 6 項）
```
※ 後三項（53／55／58）之首版改名未達「＝腳本 basename」⟹ 第二輪再改名；本表為最終名。

## §三 內容零漂移（機核）

```
備份 ~/backups/m50_alias_pre_20261214T144418Z/（8 檔 ＋ 7 支腳本）
改名前後 md5 逐對比 ⟹ 8/8 IDENTICAL：
  01_r1_content_dof.json     02_r2_anomaly_lattice.json   03_r2_operator_inventory.json
  53_r53_dump_question_lines.{json,txt}                     54_r53_question_refined.json
  55_r50_dump_a_lines.{json,txt}
⟹ 只改檔名，不動任何數值
```

## §四 為何「先改名、再重跑」係必要次序

```
① patch 6 支腳本之輸出路徑 → ② 重跑（產生新名檔）→ ③ md5 對備份核 IDENTICAL
→ ④ 刪舊名檔 → ⑤ 改文檔引用（25 處）→ ⑥ 反轉 scripts/58 之 L1.2 閘 → ⑦ 重跑 58
⟹ 每步都有機核輸出；舊檔在 ③ 之後才刪，任何一步失敗都可由備份還原
```

## §五 副作用與其檢查

```
· 文檔引用機械改寫：6 檔 25 處（docs/78｜79｜103｜105｜106｜01_problem_record）
  ⟹ 只改路徑 token，未動任何結論句；docs/106 §① 之原文結構保留 ＋ §附註記錄對照
· audit 快照：舊快照（base3–base8）含舊名 ⟹ 與新樹比對必報「缺檔」；
  ⟹ 已於 R56 後重建快照 base9，並以 base9 為 run8 之比對基準
· 高精度數字：34 條、未命中 0（不變）
```

## §六 判詞一句

```
ALIAS 由「已文檔化之例外」升為「結構上不存在」：檔名規則現在係單一規則（＝腳本 basename），
且由閘（58 之 L1.2）強制；任何未來新增腳本若輸出到不合規則嘅名字，L1.2 即 FAIL。
```