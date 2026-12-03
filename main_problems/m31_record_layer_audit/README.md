# M31 — 記錄層級審計（只開不推，audit-only）

三件事：三層量標註全掃｜`§二十四` 措辭附註｜三層 λ 搬字掃描。
**不改原文、不改結論**（append-only）。

## 結果（2026-11-28）

✅ audit-only 完成：T1 FAIL（md 8）／T2 FAIL（1）／T3 局部 FAIL（1）／T4 FAIL（11）；20 處全出 append-only 附註 diff（7 份，insert-only）。副產物：`16/41` 雙對象、`λ_B ≠ 1/Ω_Λ`、`Σγ=88` 雙重精實現。
入口：`docs/02_scan_report.md`（掃描表）｜`docs/03_annotation_diffs.md`（附註 diff）｜`final_result.md`（判詞）。

## 第二輪 audit-verify（2026-11-30）

✅ `scripts/05` §二十四 w=+3 全枚舉獨立重推 22/22｜`scripts/06` 判準↔腳本↔文檔↔數據 71/71｜`scripts/07` 新增 S5（`M₀` defect-anchor）47 block／違規 6。
漂移 1 處已修；附註套用 1/7（D5 已落 M26 §十二）；入向 M24／M26／M30 已處理。詳見 `docs/04_reaudit_report.md`。

## 入向 handoff（2026-12-03）

✅ 3 條待承接清零：M28 回執接受｜M27 兩譜約定成立（**但駁回「舊記法」措辭**，出 D8 約定總表）｜M25 defect-anchor 掃描（真缺口 5 全部已通報、0 新增）＋ `E_kchain` 0 未標。詳見 `docs/05_handoff_adjudication.md`。

## 殘留攻堅（2026-12-04）

✅ **R1 審計器自審**：揪出 1 條字面 `True` 假閘＋4 條裸數字 needle，全改真斷言（水位 77→85）｜**N1 結案**（weak 9 → 0 新違規）｜**RA3 完成**（S7 全庫除數普查：474 檔／33 記錄，風險 10 記錄）。見 `docs/06_residual_push.md`。

## 非本 M 項 → handoff（2026-12-04）

📤 **12 封 handoff**（M14 套用 5 份 diff＋23 檔；M2／M28 加 anchor；M15／M12／M13／M1／M29／M25／M6／M20 加鏈名；M23 明示約定）。全部讀回確認入目標 incoming；M31 零改兄弟檔。
