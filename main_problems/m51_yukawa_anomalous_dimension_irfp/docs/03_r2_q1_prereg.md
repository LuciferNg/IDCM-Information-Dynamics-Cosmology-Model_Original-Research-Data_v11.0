# M51 R2 預註冊 — Q1：1-loop Yukawa 反常維度之【結構導出】與係數帳（F7）

> 凍結時間：2026-12-13（跑前）
> 對應：`01_problem_record.md` §四 Q1；F7（禁抄 β/γ 表）
> 定位：本輪**唔**做完整頂點積分。本輪要判定嘅係：**邊一部分可以精確導出、邊一部分唔可以**，
> 以及「唔靠係數」可以落幾強嘅判詞。呢個係 F7 誠實化，唔係 F7 完成。

---

## §一 目標（四項，逐項可機核）

```text
A  內容表 ＋ 異常錨（精確）：SM 場之 (SU3, SU2, Y) 與四異常係數 (0,0,0,0)
B  ★ 上/下扇區之【規範量子數差異定位】：u_R 與 d_R 之 SU(3)⊗SU(2) 表示【完全相同】
   ⟹ 任一 1-loop 修正 M_u、M_d 之中，g₃²、g₂² 項【恆等】，只有 g₁² 項可差
C  ansatz 完備性：1-loop 三點函數恰好含【兩個】Yukawa 插入
   ⟹ 世代空間結構 = {Y_uY_u†, Y_dY_d†, 1·Tr(·)}；M 為 Hermitian ⟹ 3 維基底
C′ ★ 雙序不敏感：右作用 (Y_u†Y_u − Y_d†Y_d) 與左作用 (Y_uY_u† − Y_dY_d†) 之【譜相同】
   ⟹ 下面之定理唔需要先解決 Y_u 與 Y_d² 之交換次序（M50 陷阱④ 之同類風險）
D  ★★ 二分定理（本輪主結果）：設 M_u − M_d = (a−b)(Y_u†Y_u − Y_d†Y_d) + (d₁'−d₁)g₁²·1
   且 d₁ ≠ d₁'（由 B）、g₁² ≠ 0 ⟹
        固定點存在 ⟺ a ≠ b 且 Y_u†Y_u − Y_d†Y_d = κ·1（κ ≠ 0）
        a = b ⟹ 無固定點
   ⟹ 【任一情形下，1-loop Yukawa 固定點都唔可能與「上/下譜獨立」並存】
```

## §二 判據（跑前凍結）

```text
J1  A 項四異常係數必須精確為 0（Fraction）；否則輸入層錯，停
J2  B 項：u_R、d_R 之 (SU3, SU2) 表示逐項相等，Y 不等 ⟹ 通過
J3  C 項：三結構於一般參數下線性獨立（rank 3）
J4  C′ 項：Y†Y 與 YY† 之特徵多項式逐係數相等（對任意實對稱 Y）
J5  D 項：符號代數機核（sympy）：a≠b 與 a=b 兩支之結論如上
J6  係數帳：逐項標 {derived:群論} / {not-derived:需頂點積分}
    若 not-derived 非空 ⟹ 依 K1 宣佈「數值分支停」，並明示結構分支（J5）不受影響
J7  禁：不得以任何現成 β/γ 表之數字作輸入或校驗（Z1）；純 Yukawa 5y³ 與 QED-like 兩極限
    本輪【未執行】（需完整頂點積分）⟹ 記錄為 method_status = not_established
```

## §三 交付

```text
scripts/02_r2_q1_structure.py｜data/02_r2_q1_structure.json｜logs/02_r2_q1_structure.txt
docs/04_r2_q1_result.md
```
