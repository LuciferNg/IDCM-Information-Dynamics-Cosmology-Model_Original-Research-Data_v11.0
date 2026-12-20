# M51 八步收尾 — audit-verify 報告（步 ②③⑥）

> 執行：`scripts/10_audit_verify.py`（**13/13 PASS、EXIT=0**）
> 日誌 `logs/10_audit_verify.txt`｜數據 `data/10_audit_verify.json`
> 本報告兩次執行：R11 首跑 10/13（三 FAIL 皆真缺口）⟹ 修 ⟹ R12 後重跑 13/13

---

## §一 檢查組（A–H）

```text
A 歸檔完整     每支正典腳本 ↔ data ↔ logs 之 stem 逐字相等；全部 scripts/NN_*.py 已歸類
B 水位一致     log 之 RESULT n/n ↔ data 之 n_pass/n_total 逐支相等；合計 = 131/131
C ★ 冪等重跑   10 支全部 rc=0、RESULT 行與既有 log 逐字相同、data/*.json md5 逐支不變
D 文檔溯源     25 條頭條數字逐條對回 data；四件套皆載當前水位
E 佔位閘       禁 chk(...,True,)、or True、True if False、and True ⟹ 10 支全清
F registry     state=closed／verdict=negative／updated=2026-12-13（README／SESSION_START／01_problem_record）
G 跨記錄       M50 之 b₀=7、b₁=26、α*/π=76/35（data/04）與 Clebsch（final_result）只讀核對
H frozen 成對  7 份 *.runN_FROZEN 皆有正典兄弟，無孤兒
```

**C 組係最強證據**：唔係讀檔比對，而係**真跑 10 支**（含 mpmath 極點積分），
逐支比 md5 與 RESULT 行 ⟹ data 與腳本今日仍互相推出，零漂移。

## §二 首跑抓到的三個真缺口（全數已修）

```text
① ★ stem 不對齊（A1 FAIL）
   scripts/07_r8_ward_check.py        ↔ data|logs/07_r8_ward.*
   scripts/09_r10_routeA_consequence.py ↔ data|logs/09_r10_routeA.*
   ⟹ 已統一至腳本 basename；腳本內輸出路徑＋4 份 doc 之指針同步（結論零改動）
   原始產物 ~/backups/m51_stemfix_*/；修法支 scripts/94_fix_stem_alignment.py
② 四件套水位 stale（D2 FAIL）
   final_result.md 停於 100/100 與 104/104；SESSION_START／01_problem_record 無水位行
   ⟹ 已由 final_result 補記五、SESSION_START §十四、01_problem_record §十六 統一至 116/116
③ 審計器自身兩處檢查式錯（D1 FAIL：docs/14「7/3」實存於 docs/16；c_num/c_pred 用字串全等）
   ⟹ 已改前綴比對與正確 doc；改後重跑全中
```

## §三 步 ⑥：M52 回執之受影響範圍（R12）

```text
觸發：M52 2026-12-14T01:18:52 回執 ⟹ M50 R42 之 v₃ 取錯軸（秩 2 非 3；Y22 = Y33 非 Y33 = Y11）
受影響：R1（秩／參數數／單項關係）、R5（J8 例）、R10（例 |V_us|、dof 帳）
不受影響：R2（二分定理）、R3（跑動）、R6（hypercharge）、R7–R9（極點）—— 皆基底無關或與紋理無關
處置：R12 重算（15/15）⟹ docs/02、10、20 各立 §更正；四件套＋總帳同步
交棒：M51 → M52（回執＋新結果）、M51 → M50（R42 更正告知）
詳見 docs/23_r12_result.md
```

## §四 步 ⑥ 後再審計

```text
R12 落地後重跑 scripts/10_audit_verify.py ⟹ 13/13 PASS
  B1 由「9 支」升為「10 支全對」；B2 131/131
  C1/C2 10/10 一致、10/10 byte-identical
  D2 四件套皆載 131/131
  H1 7 份 frozen 成對
```

## §五 一句

```text
審計唔係儀式：首跑三 FAIL 全部係真缺口（stem 兩處、水位 stale 三件、審計器自身兩處）；
修完之後最有價值嘅一步係 ⑥ —— 上游一個軸取錯，本記錄三個數字錯，但三條主定理一條都冇倒。
```
