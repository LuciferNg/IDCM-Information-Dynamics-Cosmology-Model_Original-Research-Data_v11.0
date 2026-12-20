# M63 — 標度錨結構化層

> 狀態：🔴 **`closed`／`verdict = negative`**（2026-12-19 收案；同日完成八步收尾輪）｜開檔 2026-12-19 M53 session
> 判：H2 **標度差**（計數差 REFUTED）｜H1 ✗｜H3 ✗｜**H4 【封】**（A 永久為外部輸入／modulus）
> 機核：**166 檢查 0 FAIL**（25＋17＋15＋6＋12＋17＋11＋9＋8＋6＋8 生產 ＋ 03 審計 17/17 ＋ 06 記錄層 15/15）
> 逐支：01 25/25｜02 17/17｜03 17/17｜04 15/15｜05 6/6｜06 15/15｜07 12/12｜08 17/17｜09 11/11｜10 9/9｜11 8/8｜12 6/6｜13 8/8
> R3 ⟹ T-M63-3 型式封閉（0/10 類）；R5 ⟹ 殘留 Z1–Z3 全關
> R4 入站回執核實 ⟹ 判詞可被第三方重建（M53 由我方 data 重建矩陣）；44 = ω_site/ω_ring
> 權威摘要 `final_result.md`，細目 `docs/01`–`docs/04`

## 位置

```
main_problems/m63_scale_anchor_structuring/   （v11.0）
```

## 一句話

```
M53 證得「一般族 0 條預言、唯一 0-dof 入口 = 標度族（形狀不動）」。
本記錄攻：把標度族之 A 由【外部輸入】變為【結構指派】—— 即 H4 之實質內容。
```

## 檔案

```
01_problem_record.md   骨架 F1–F5／H1–H4／E1–E4（§一–§七）＋ 執行結果 §八／殘留 §九／現行機器塊 §十
SESSION_START.md       入口（§八 = 本 session 記錄：兩輪判詞與閘活體實證）
final_result.md        權威摘要（判詞九條、作廢清單、依賴、產物）
docs/00_r1_r2_prereg.md      判準凍結（K1／K2／A1／A2；跑前寫死）
docs/01_r1_h2_verdict.md     H2 判詞（標度差；ω_ring 精確消去；25/25）
docs/02_r2_h4_nogo.md        H1／H4 判詞（列空間 rank 14／nullity 5；17/17）
docs/03_closeout.md          收尾審計（L1/L2/L3、確定性、假綠普查、閘實證；17/17，動態 glob 覆蓋全支）
docs/04_r3_scope_widening.md R3 自我證偽輪（8 類候選 0 存活；錨 dof 1+1=2；d=1 預言級否證；15/15）
docs/05_r4_receipt_check.md  R4 入站回執核實（M53 三項全通過；T4 乘純計數不變性；44 = ω_site/ω_ring；6/6）
docs/06_record_integrity.md  記錄層完整審計（檔件對位＋A1f–A1j＋B8 autosave＋數字溯源＋斷鏈＋四件套；14/14）
docs/07_upstream_and_residuals.md 上游漂移台帳（12/12）＋殘留／新開放問題總表（⑧ 步產物）
docs/08_r5_residuals.md     R5 殘留攻堅（Z1／Z2／Z3 全關；N1 擴至 10 類；N3 歸屬；17/17）
docs/09_r6_sector_purity.md R6 作用量扇區純度（T-M63-4；★判準已撤回，見 §七；11/11）
docs/10_r7_receipt_correction.md R7 回執強制更正（ζ=M_Pl·λ、[W]=1 ⟹ ζWR 混合；T-M63-4′；Z4 關閉；9/9）
docs/11_r8_internal_digestion.md R8 殘留本 M 內消化（禁逆版本發還；ξ_eff=1/(123μ)；候選 ξ=2/123 否證；8/8）
docs/12_r9_potential_scale_immunity.md R9 ⟨W⟩²=123/2 標度免疫；T-M63-4′ 錐論撤回；重開兩類；N3 發還 M6；6/6
docs/13_r10_dissolution.md      R10 兩邊夾死 ⟹ 判詞升級【dissolution】；潔淨 991 候選 0 命中；更正跨錨行措辭；8/8
scripts/01 … 04｜data/01 … 04｜logs/01 … 04（含 01_run1_withfail.txt）
```

## 產物對位表（ALIAS；**禁改名 —— 改名會斷文檔引用**）

```
scripts/01_r1_h2_scale_vs_count.py     ↔ data/01_r1_h2.json      ↔ logs/01_r1_h2.txt      （首跑：logs/01_run1_withfail.txt）
scripts/02_r2_h1_anchor_ledger.py      ↔ data/02_r2_ledger.json  ↔ logs/02_r2_ledger.txt
scripts/04_r3_scope_widening.py        ↔ data/04_r3_scope.json   ↔ logs/04_r3_scope.txt
scripts/05_r4_receipt_verification.py  ↔ data/05_r4_receipt.json ↔ logs/05_r4_receipt.txt  （首跑：logs/05_run1_withfail.txt）
scripts/03_audit_closeout.py           ↔ data/03_audit.json      ↔ logs/03_audit.txt      （聚合審計，排尾）
scripts/06_record_integrity.py         ↔ data/06_record_integrity.json ↔ logs/06_record_integrity.txt（記錄層審計，最後）
scripts/00_snapshot.sh                 → data/snapshots/<ts>/MANIFEST.sha256（in-record autosave，保留最近 5 份）
```

★ 資料檔 stem 與腳本 basename 之差異（`01_r1_h2_scale_vs_count` vs `01_r1_h2`）**係開檔時定名**，
已寫入 `scripts/06_record_integrity.py` 之顯式 ALIAS 表；審計逐支對位（A1j），**唔准為整齊而批次改名**。

## 重跑指令（全支；審計支排最後）

```bash
# 重跑：先 snapshot，再逐支生產（**canonical log 名**，見上表 ALIAS），最後兩支審計（03 讀其他支 data；06 讀全部）
bash scripts/00_snapshot.sh
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_r1_h2_scale_vs_count.py    > logs/01_r1_h2.txt      2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/02_r2_h1_anchor_ledger.py     > logs/02_r2_ledger.txt  2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/04_r3_scope_widening.py       > logs/04_r3_scope.txt   2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/05_r4_receipt_verification.py > logs/05_r4_receipt.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/07_upstream_drift.py          > logs/07_upstream_drift.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/08_r5_residuals.py            > logs/08_r5_residuals.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/09_r6_sector_purity.py         > logs/09_r6_sector_purity.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/10_r7_receipt_correction.py     > logs/10_r7_receipt_correction.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/11_r8_internal_digestion.py     > logs/11_r8_internal_digestion.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/12_r9_potential_scale_immunity.py > logs/12_r9_potential_scale_immunity.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/13_r10_dissolution.py          > logs/13_r10_dissolution.txt 2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/03_audit_closeout.py          > logs/03_audit.txt      2>&1 || exit 1
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/06_record_integrity.py        > logs/06_record_integrity.txt 2>&1 || exit 1
```

> ⚠ 逐支以**固定 canonical 名**重定向（見產物對位表）；若用 `$(basename …)` 一類動態命名，會多出
> `01_r1_h2_scale_vs_count.txt` 型**重複 log**（舊產物名，缺 canonical 短名），A1j 對位即對唔上。
> 本輪曾實測踩到此坑並已清除；審計 A14 會把帶前綴之舊名當斷鏈，故舊名一律唔寫前綴。

## 重開條件（H4）

```
新增一條關係：同時含 M₀ 與 (M_Pl｜ω_ring)、不引入新變量、零新常數、附樣本外預言
⟹ 令 v = e_a − e_g ∈ rowspan(A_ℒ) ⟹ H4 重開（scripts/02 判準即可機核；A3／A3b 為示範形式）
```

## 邊界（不處理）

```
β／IRFP／極點            → M51（唯讀）
matching-scale 數值      → M50（唯讀）
M₀ 標度 live routes      → M30（唯讀；A/D/C 已死）
v10 O38                  → 只作歷史旁證，非權威（跨版本）
```

## 來源

```
M53 docs/15（T-M53-S 退化族判準）、docs/17（T-M53-T 軌道引理）、docs/18（可移植套件 §五④）
register：M53 → M63 handoff（XC2／XC4 移交）
```
