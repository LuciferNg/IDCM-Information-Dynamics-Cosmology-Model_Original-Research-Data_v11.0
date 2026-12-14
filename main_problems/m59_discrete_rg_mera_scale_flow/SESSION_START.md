# M59 SESSION_START — 離散 RG／MERA 標度流

## §一 第一動作

```text
讀三檔後寫 docs/01_r1_prereg.md：
  1. m30_m0_scale_live_routes/final_result.md（A/D/C 死、ZK1–3 殘）
  2. m8_m0_fan_rederivation/01_problem_record.md（M₀ 之既有框架）
  3. 本目錄 01_problem_record.md §一
第一輪建議 Q1：先把「d_eff 由遞歸深度定義」寫成可執行遞歸（明確規則），
  再問佢給唔給出 log₁₀(M_Pl/M₀) ≈ 17–18。
```

## §二 已知陷阱

```text
① M₀ 之【絕對值】係單位 artifact（O38）；真缺口 = N_O38（無量綱）之比
   ⟹ 任何「推 M₀」之計算先要講清楚係推比值定推絕對值
② M30 已封 A/D/C ⟹ 唔可以重推同一批通道（禁區）
③ MERA 之 bond dimension 唔係自由參數時才可以做預言；否則只係加參數
④ 「分形 R」之遞歸深度 vs 標度：深度係整數，標度係連續 ⟹ 兩者之對應要明寫
```

## §三 環境

```text
/usr/bin/python3；PYTHONDONTWRITEBYTECODE=1；精確算術優先
大型遞歸先估成本再跑；timeout ≤ 600，>600 轉 background ＋ notify
```

## §四 邊界

```text
只做標度流／d_eff；唔做味譜；跨 M 更正走 register handoff
```
