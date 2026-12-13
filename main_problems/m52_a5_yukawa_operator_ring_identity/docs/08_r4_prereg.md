# M52 R4 預註冊 — Q3 補完：cross-rep（3,3′）分枝之簡併與 CP 檢查

> 凍結時間：2026-12-14（跑之前）。承接 R1（cross-rep 維數已算）與 R3（同 rep 之簡併 no-go）。
> 範圍**不擴**：仍係單一 5-flavon、m = 2、dim-4 Yukawa、A₅ 條件性。

---

## §一 問題（跑前寫死）

```text
Q3-補 cross-rep：ū ∈ V₃、Q ∈ V₃′（或反向）。此時
  · Y 係 V₃ → V₃′ 之映射，【冇】Sym²／Λ² 分解 ⟹ 冇「Y^{ij} = Y^{ji}」可言；
  · 質量² = M = B₃′⁻¹ · Y · B₃⁻¹ · Yᵀ（B 各 rep 之不變型，維數各 1）之特徵值；
  · 問題：(a) Y 之空間維數 = n_2(3,3′;5) = 3（R1 已算）？(b) 軸方向有無【強制簡併】？
          (c) 單 flavon 之下可否有 CP？
```

## §二 判準（凍結）

```text
V1  (3,3′;5;2) 顯式算子空間維數 = 3 = 特徵標值；且全 60 元素等變（同 R1 之方法）。
V2  「無對稱性可言」之機核：Yᵀ 是否落在同一算子空間？預期【否】（cross-rep 無 Sym² 通道）。
    若 Yᵀ 落入 ⟹ 判 cross-rep 亦恒對稱（與預期相反 ⟹ 需重審，記 FAIL）。
V3  不變型：B₃、B₃′ 各解空間維數 = 1、對稱、det ≠ 0。
V4  軸方向（v₅、v₃）：對 span 內樣本與 7×7 網格，M 之判別式
    Δ = 18tsd − 4t³d + t²s² − 4s³ − 27d²（t,s,d = tr, e₂, det）是否恆 0？
    ⟹ 判「cross-rep 軸分枝是否亦被簡併判死」。
V5  一致性：M 於 congruence 換基下相似（特徵值基無關）—— 一次機核。
V6  ★ CP：Y(φ) 對 φ 係二次齊次 ⟹ 對任意 z：Y(z·v) = z²·Y(v)（對 v₅ 與一般方向各驗 3 個 z）。
    ⟹ 單 flavon 之下每扇區只多一個【共同】相位因子 ⟹ 相對相位不可得 ⟹ CKM 實 ⟹ δ ∈ {0,π}
    ⟹ 與觀測（δ ≈ 1.2 rad）衝突 ⟹ 單 flavon 之【任何】rep 指派皆無 CP。
    本判準須對 (3,3) 與 (3,3′) 兩者都機核（不只 cross-rep）。
```

## §三 判詞規則（凍結）

```text
W1 若 V1 ∧ V3 ∧ V5 成立：cross-rep 之算子空間與質量譜皆 well-defined（可續談）。
W2 V4 之結果兩種皆可判（恆 0 = 亦死於簡併；不恆 0 = 唔死於簡併，但見 W3）。
W3 若 V6 成立：單 flavon 之全部 rep 指派皆死於 CP（與 W2 無關）⟹ Q4 之「不可行」升級為
   「單 flavon 整體無 CP ⟹ 最小版整體無預言」；且此結論唔依賴 rep 指派、唔依賴 m。
W4 不得以 cross-rep 避開簡併為由宣稱路線 A 復活（V6 已封）。
```

## §四 交付

```text
docs/08_r4_prereg.md → scripts/04_r4_crossrep.py → docs/09_r4_result.md
＋ data/04_r4_crossrep.json ＋ logs/04_r4_crossrep.txt
```
