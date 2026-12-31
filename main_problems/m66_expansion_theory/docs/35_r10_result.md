# M66 docs/35 — R10 結果（2026-12-31）：單位佔用之來源檢 4/4 PASS

> 腳本 `scripts/14_r10_unit_occupation.py`（dps=50）→ `data/14_r10_unit_occupation.json`｜`logs/14_r10_unit_occupation.txt`
> 判據見 `docs/34_r10_prereg.md`

## §一 結果

```text
X1 γ₂₂ = μ² 恰（θ₂₂ = π/4 ⟹ sin²=1/2）；#{n: γ_n<μ²} = 21 = K(0) ⟹ 窗 = subgap 模集（z=0 精確）
X2 權重算符冪等 ⇔ w=1：P_K²=P_K，特徵值 ∈{0,1}，Tr(P_K)=K（K=21,28）
X3 閾值規則 T(z)=μ²(1+z/17)^p 唔生 K(z) 階梯：
   p 掃 0.30..1.50（1701 z 點）min mismatch = 542/1701（p=0.51）；p=0.57 → 1091
   根因：γ₂₂=μ² 邊界 ⟹ z→0+ 即跳（z=0.005：Kst=21 vs 閾值 22）
X4 弱一致（只 7 個跳點）：p ∈ (0.528979, 0.596143)（含 4/7=0.5714、5/9=0.5556）——非規則
```

## §二 判

```text
單位佔用（w=1）仍未導 🔴：
  唯一結構 = 「w=1 ⟺ 權重算符為投影（冪等⟹特徵值 0/1）」＋「窗 = subgap 模集」
  閾值動力學（把 K(z) 階梯由 T(z) 產生）失敗 ⟹ ③ 維持 conditional counting
①③ 之不變條件：counting（R9 選中）+ 投影冪等（X2）+ subgap 窗（X1）
```
