# M26 — 乘積譜質量載體

問：`λ_{n,ℓ} = γ_n·μ_ℓ` 能否承載粒子質量比？缺口 = **選模律**。

**判：🔴 否證（T1 承載力 ✅；T2 選模律 🔴；T3 預言 🔴）**
承載力足夠（6.186e9，裕度 7.73e4×）；死因 = 無律 ＋ 逐比硬排除（μ/e 6 組合全排除）＋ 格點身份被密度殺（`ε★(5σ) = 3.816e−11`）。

- 起手：`SESSION_START.md`
- 賬本：`01_problem_record.md`（§十–§十四 = 各輪索引、更正與審計）
- 結論：`final_result.md`
- 判準（執行前凍結）：`docs/01_r1_gate_and_frozen_criteria.md`
- 分節：`docs/02`（R1 裁定＋承載力）｜`docs/03`（格點＋密度殺＋ε★）｜`docs/04`（律＋null）｜`docs/05`（剛性＋封閉表）｜`docs/06`（R5：完備可達集＋逐比硬排除＋P6 等變 no-go＋差值讀法）｜`docs/07`（入站 handoff 裁定）｜`docs/08`（ZK1 分形遞歸判死）｜**`docs/09`（收尾審計：全鏈重跑／漂移掃描／殘留盤點）**
- 腳本：`scripts/00`–`16`｜數據：`data/*.json`（17）＋ `data/run_*.log`（含 `audit_rerun*.log`）
- 前置：M14 `docs/49` §四十／§四十一（裸 γ 三判死）、P10（樹譜 34 模）、M6（dof=1）

狀態：closed ｜ verdict = falsified ｜ scripts 17 ｜ docs 13 ｜ data 17 JSON ＋ 18 log
審計：v2（2026-12-03）16/16 stdout identical、16/16 JSON sha256 identical、L3 26/26（docs/09 §十）
生效值：池 = 126,831（完備）｜`ε★(5σ) = 3.816e−11`｜μ/e 6 組合全排除（最弱 375.7σ）｜τ/μ 排除限 88/90 環（176 環 0.26σ）
殘留：P5／P7（M26 側已封 docs/11）｜P8 → M4／M33、P9 → M12（已 handoff）｜N1／N2 本載體內判死（docs/12）｜N3 已封（docs/10）｜N4 → M34
