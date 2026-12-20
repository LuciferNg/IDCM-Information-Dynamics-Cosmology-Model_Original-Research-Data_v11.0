# M57 R19 預註冊 — 殘留 A1（(4,5) 通道）＋ C4（兩軸之度規關係）＋ quartic 幅度

> 凍結時刻：2026-12-17（**跑前寫死**）｜輪次：R19

## §一 目標（承接 §二十三 之 A1、C4、A1b）

```text
T1（A1）  (4,5) 通道：4⊗5 = 3⊕3'⊕4⊕2·5 ⟹ 分 isotypic 求 Hom_G(Sym²V₅, ·)，總維應 = 5
          再於 v₅／v₃／一般求「求值秩」與矩陣秩（4×5 之 reshape）
T2（C4）  fix(R5ᵀ) 與 fix(R5) 之關係：預言 v(fix R5ᵀ) ∝ MF · v(fix R5)（MF = V₅ 之不變形）
          ⟹ 若成立，兩者係同一結構物之度規對偶 ⟹ 「1 bit 自由」之疑【不成立】
T3（A1b） quartic 幅度：dim Hom(Sym⁴V₅, Sym²V₃) = mult(1)+mult(5) 由特徵標給；應 = 12（與 R15 一致）
          並算 v₅ 上之殘餘對稱上界
```

## §二 凍結預言

```text
P1  dim Hom(Sym²V₅, 4⊗5) = 5；分解為 4-piece（1）＋ 5-isotypic（4）
P2  (4,5) 之求值秩：一般 < 5（因 4×5 之 ℤ₅ 不變空間受限）；v₅ 更低
P3  v(fix R5ᵀ) ∝ MAT_ETA · v(fix R5)（五重軸）、同式於三重軸
P4  dim Hom(Sym⁴V₅, Sym²V₃) = 12（＝ R15 之 dim，互核）
```

## §三 判死

```text
D1  若 P3 不成立 ⟹ 兩軸之差非純度規 ⟹ C4 之「1 bit」疑保留，須另行裁定（cross-O）
D2  若 P1 ≠ 5 ⟹ 分解或特徵標機具錯 ⟹ 停
D3  禁以「4×5 之 reshape 秩」當物理夸克質量數（該通道之指標結構未立）—— 只報秩，不貼標籤
```

## §四 輸出

```text
docs/32_r19_prereg.md（本檔）→ scripts/19_r19_a1_c4_quartic.py → data/19 → logs/19 → docs/33_r19_result.md
```