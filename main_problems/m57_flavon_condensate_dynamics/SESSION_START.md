# M57 SESSION_START — flavon 凝聚動力學

> 只開不推：本檔為新 session 之入口。**先讀 §一，再決定第一輪。**

---

## §一 第一動作（成本最低、資訊量最大）

```text
讀三個檔，然後寫 docs/01_r1_prereg.md：
  1. m50_field_theory_restart/01_problem_record.md §R38/R39（位能 3 參數、方向判準）
  2. m52_a5_yukawa_operator_ring_identity/01_problem_record.md §十七（凝聚形式與邊界）
  3. 本目錄 01_problem_record.md §一/§五
第一輪建議 Q1【存在性】：以既有譜量寫 1-loop CW 位能，判 μ² 之臨界值是否存在
  ⟹ 輸出「可凝聚 / 不可凝聚 + 機制」，禁「視乎參數」。
```

## §二 已知陷阱（由 M50/M52 實錄搬入）

```text
① A₅ 係【有限群】⟹ φ 之商空間維數仍 5（模標度 4 個形狀自由度），唔係 5−3
② 軸 VEV 之穩定子 = 正規化子（D₅ 階 10／S₃ 階 6），唔係循環群
③ 位能只可用 degree ≤ 4 不變量（n₁=0、n₂=1、n₄=2 ⟹ 至多 3 耦合）
   ⟹ 臨界集維數 ≥ 2（秩不足論證）⟹ 唔可以假設方向被釘死
④ 單凝聚 ⟹ Y 實 ⟹ 無 CP；要 CP 必須 ≥2 凝聚（M50 R42／M52 R8 荷向量判準）
⑤ 禁以「flavon 係新場」之默認寫法；正確形式 = 既有 5-plet 之有序參量
⑥ 45 族／46 族等「族」之說法要先核來源，禁憑印象
```

## §三 環境

```text
/usr/bin/python3（勿用 miniforge 之 python3）
PYTHONDONTWRITEBYTECODE=1
精確算術優先：Fraction／ℚ(√5)；浮點只用於明示 MC 與最終顯示
terminal timeout ≤ 600；>600 自動轉 background＋notify
```

## §四 邊界

```text
· 本 M 只做【凝聚之存在／時序／殘餘】，唔做味譜數值
· 任何跨 M 之更正要經 register handoff，禁改他人檔案
· 每輪先寫 docs/0x_prereg.md 凍結判準；FAIL 原樣留痕
```
