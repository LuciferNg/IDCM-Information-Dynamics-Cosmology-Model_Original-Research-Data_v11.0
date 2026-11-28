# M26 SESSION_START — 乘積譜質量載體

<!-- registry
pid:     M26
title:   乘積譜質量載體：λ_{n,m} = γ_n·μ_m 能否承載質量比
state:   closed
verdict: falsified
flags:   t1-pass; t2-falsified; t3-falsified; lattice-density-killed; rigid-negative
owner:   M26
created: 2026-11-27
prereq:  M14 §四十／§四十一, M6, M8
source:  調律者 2026-11-27「各自分派到新M另開session執行」
-->

> **狀態**: 🔴 已否證（2026-11-28 第一輪 R1–R4 完成；見 `docs/01`–`05`、`final_result.md`、`01_problem_record.md` §十）

## 一、打開即讀

1. `01_problem_record.md` §一–§三（問題、判準、前置）
2. M14 `docs/49` §四十／§四十一（死因原文，**唔准重推**）
3. M14 `docs/57` §十三（路線 Ⅰ 之原文）

## 二、本 M 要答嘅一句

> 裸 γ 鏈跨 820 而死。乘積譜 `γ_n·μ_m` 跨 ~10^60。**問題唔係跨度，而係選模律。**

## 三、第一步（開推時）

```
R1  核樹譜 μ_m = φ^(N_d·L−m) 之出處與精度（先證式，後用式）
R2  列結構性選模律候選，每候選事前寫死判準
R3  盲測（留出 2 比）＋ MC null 10⁷
```

## 四、禁區

```
✗ 裸 γ 承載質量（M14 三判死）｜✗ φ-冪擬合／事後反解｜✗ 以觀測反解 (n,m)
✗ C_f 三通道｜✗ 本 M 外檔案寫入（跨 M 只經 register）
```

## 五、陷阱（先寫落）

```
⚠️ 樹譜式未經本 M 核 ⟹ 不得當已證
⚠️ 44×292 組合 ⟹ ill-posed 風險高；無律即停，唔准掃描湊比
⚠️ 1% 門檻先寫死；任何事後放寬 ⟹ 整輪作廢
```

## 六、四件套

`01_problem_record.md`（賬本）｜`SESSION_START.md`（本檔）｜`README.md`（導引）｜`final_result.md`（開推後才建）
