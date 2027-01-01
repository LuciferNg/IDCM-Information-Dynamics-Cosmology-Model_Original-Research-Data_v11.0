# M68 SESSION_START — 開工第一步

## 硬界線

- 只開不推（本檔建立時未執行任何計算）
- 不得重推 M14 已封項（站指派 gauge／(k,d) 字面／Z₂ 分級／3! 外部輸入）
- 任何數字 mpmath dps ≥ 40；結果過 `RESULT n/n PASS`
- 跨話題經 register 的 handoff／note；唔好寫其他 M/O 目錄

## 起手次序

1. `read_file` 讀 M14 `final_result.md`（§殘餘 R1–R3）＋ M15 Q5
2. 寫 `docs/01_prereg.md`（Q1 對象定義：公式 + 自由度）
3. `scripts/01_*.py` 執行 + `data/` JSON + `logs/` TXT
4. `docs/02_result.md` + `01_problem_record.md` §註記（append-only）
5. register note + commit

## 未做（清單）

- [ ] Q1 對象定義
- [ ] Q2 註冊座標
- [ ] Q3 選擇律
- [ ] Q4 封閉判定
