# M58 SESSION_START — 多凝聚相對相位與 CP

## §一 第一動作

```text
讀三檔後寫 docs/01_r1_prereg.md：
  1. m50_field_theory_restart/01_problem_record.md §R45（兩 flavon 位能、V 形狀）
  2. m52_.../01_problem_record.md §十八（R8：荷向量秩判準）＋ docs/17_r8_result.md
  3. 本目錄 01_problem_record.md §一
第一輪建議 Q1：寫 θ 之 EOM（含 3Hθ̇），判是否存在「非 0,π」之吸引子；
  若位能只有 cosθ、cos²θ 兩項 ⟹ 先問：駐點是否恆為 0,π 抑或存在 cos θ₀ = −B₁/(2B₂) 之解。
```

## §二 已知陷阱

```text
① 單凝聚無 CP 係【定理】（M50 R42／M52 R4/R8），唔可以再試「單凝聚 + 特別相位」
② CP 之【存在】與 CP 之【值】係兩件事：M52 R8 只答前者
③ 位能三項 ⟹ 駐點方程係 cosθ 之二次 ⟹ 存在 cosθ₀ = −B₁/(2B₂) 之【可能】；
   但係否在 physical range 取決於 |B₁| ≤ 2|B₂| ⟹ 要機核，唔可以假設
④ 缺陷張力之 CMB 限制要指明來源，禁憑印象
```

## §三 環境

```text
/usr/bin/python3；PYTHONDONTWRITEBYTECODE=1；精確算術優先；timeout ≤ 600
```

## §四 邊界

```text
只做 θ 之演化與缺陷；唔做味譜數值；跨 M 更正走 register handoff
```
