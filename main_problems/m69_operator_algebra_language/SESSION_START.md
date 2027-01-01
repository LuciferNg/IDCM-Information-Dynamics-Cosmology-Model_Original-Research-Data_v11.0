# M69 SESSION_START — 開工第一步

## 硬界線

- 只開不推（本檔建立時未執行任何計算）
- 不得把 subspace-only 當定理；要先寫 P1（交換 A 反例）／P2（M_n 唯一性）
- mpmath dps ≥ 40；結果 `RESULT n/n PASS`
- 跨話題經 register；唔好寫其他 M/O 目錄

## 起手次序

1. `read_file` M66 docs/40、docs/44、docs/33
2. 寫 `docs/01_prereg.md`（Q1 對象 + P1/P2）
3. `scripts/01_*.py`（A=M_44 之 tracial state 唯一性；A=ℂ^88 反例）
4. `docs/02_result.md`；`01_problem_record.md` §註記（append-only）
5. register note + commit

## 未做（清單）

- [ ] Q1 對象 (A,H,D,Γ) 定義
- [ ] Q2 trace 唯一性 ⟹ w=1
- [ ] Q3 譜作用量計數
- [ ] Q4 dictionary 落地
