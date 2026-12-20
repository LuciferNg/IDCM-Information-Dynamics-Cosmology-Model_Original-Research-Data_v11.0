# M57 R20 預註冊 — AK1 發還（basis-free 秩）＋ M50 矩陣對照（case a/b/c）

> 凍結時刻：2026-12-20（**跑前寫死**）｜輪次：R20
> 入站：M50 R61（docs/122 §一，發還 AK1，三選一）＋ M50 R59 回執回應（docs/119，附顯式矩陣）

## §一 目標

```text
T1  對照 M50 所交付之 R5[g₃]、R5[g₅] 與本 O 之 ρ₅：判 (a) 相等／(b) 轉置／(c) 皆否
T2  AK1 之答覆（選 ①）：證明 r(φ) := dim im(ev_φ) 係 basis-free；
    並以【隨機有理基變換 S】機核：r 於 ρ' = SρS⁻¹、φ' = Sφ 下不變
T3  反面：同一 basis-free 定義下，MF-對偶射線之 r 不同 ⟹ 分歧來自【射線】而非【定義】
```

## §二 凍結預言

```text
P1  M50 之矩陣與本 O 之 ρ₅ 恰為某置換之【轉置】（case b）—— 由兩邊 rank 數字互為鏡像推測
P2  r 於基變換下不變（basis-free）—— 逐例機核
P3  r(fix(R5)) = 2、r(fix(R5ᵀ)) = 3（本 O，同 R18/R19）
P4  若 P1 成立 ⟹ M50 之 v_r → 3、v_l → 2 與本 O 互換而一致 ⟹ 無矛盾
```

## §三 判死

```text
D1  若 P2 不成立 ⟹ r 並非 basis-free ⟹ AK1 走 ② 之路（不存在此定義）
D2  若 case (c) ⟹ 兩表象不等價，須另立對照表（AK1 走 ③）
D3  禁以「rank 數字相符」代替矩陣逐 entry 核對
```

## §四 輸出

```text
docs/35_r20_prereg.md（本檔）→ scripts/20_r20_ak1_basis_free.py → data/20 → logs/20
→ docs/36_r20_result.md（＋回執 M50）
```