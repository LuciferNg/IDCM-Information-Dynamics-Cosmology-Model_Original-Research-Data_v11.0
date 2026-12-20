# M27 — Δ 三-代分解（🔴 否證，2026-11-28）

> **狀態**: closed｜verdict falsified（路線 Ⅱ 判死；見 `docs/06_verdict.md`）
> **水位**: `ledger 248`（00–06＋08–13 自身 checks 和）｜審計：`data/07_audit_verify.json` 之 `result_line`

問：43 類 ∖ 單元軌 `Δ=43` ⟹ `42 = 3×14`。**三類上是否有結構量恆定？**
答：**無** —— 非退化且三類恆定者只有 `Δ mod 3` 殘差本身 ⟹ 零信息 ⟹ 關閉。

**判詞一句**：43 個 Δ 標籤 = **22 個物理軌**（`δ = min(Δ,44−Δ)`）之 **Z₂ 雙覆蓋**（`43 = 2·21+1`）；
`Δ mod 3` 三分切開 **14/21** 個物理軌（同一軌兩標籤落不同世代）⟹ **非協變** ⟹ 非算子譜扇區。
MC null 10⁷：`p = 0.5416615`／`p_F = 0.9995224`（與隨機 14/14/14 標籤統計不可分）。

- 判詞：`docs/06_verdict.md`｜約定：`docs/01`｜R1 清單：`docs/02`｜no-go：`docs/03`｜null：`docs/04`｜Q2/Q4：`docs/05`
- 腳本清冊：`docs/07`｜審計報告：`docs/08`｜handoff 賬目＋殘留：`docs/09`｜殘留續推（無 ℤ/3 定理）：`docs/10`｜回執＋鏈特定性 T-A10：`docs/11`｜N3 判準 T-A11：`docs/12`｜N4（選擇障礙）T-A12：`docs/13`｜handoff 賬目（15 判據）：`docs/14`｜入向回執獨立重算（17 條全處理）：`docs/15`
- 起手：`SESSION_START.md`｜賬本：`01_problem_record.md`｜摘要：`final_result.md`
- **四件套**（本記錄之「四件」）：`README.md`、`SESSION_START.md`、`01_problem_record.md`、`final_result.md`（本記錄無 `problem_start.md`；M 系列以 `SESSION_START.md` 為起手，故四件套即上述四份）

## 階段性 closeout（2026-12-04）

```
狀態：closed / falsified｜階段凍結，待新結構
入向 18（全部已處理）｜出向 28（M31 8｜M12 7｜M15 6｜M14 2｜M21 2）｜待承接 0
殘留：R1 🔴（M15 自領）｜R4 🟡（M12）｜N5 🟡（M31）｜其餘 6 項已封／已結
續推條件：見 01_problem_record §28.7 五條重開條件；封條見 §28.8
```
