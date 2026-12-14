# M52 R15 結果 — cross-rep 高階：m=3 秩 6/1/2（關係 3/8/7）；m=4 秩【未定】＋乘積法結構障礙

> 執行：`scripts/16_r15_crossrep_high.py`（**12 PASS、0 FAIL、EXIT=0**）
> 判準：`docs/31_r15_prereg.md`（U1–U5）
> 數據 `data/16_r15_crossrep_high.json`｜日誌 `logs/16_r15_crossrep_high.txt`

---

## §一 判詞（三句）

```text
① cross-rep m=3：空間維數 = 6（特徵標 3+3 與顯式 315 未知數一致）
   求值秩 = 6（一般）／1（v₅）／2（v₃）⟹ 關係數 = 3 / 8 / 7
   ★ 一般方向 3 條 < 同 rep 之 4 條；且 v₅ 之秩 1 ⟹ 8 條關係（= R11 之最大值）
② ★ 結構障礙（新）：3⊗3′ = 4⊕5，不含單態 ⟹「Y·M 型」乘積唔係不變量；
   cross-rep 唯一可用乘積 = η·Y（3 個）⟹ R14 之乘積法【不能用於 cross-rep】。
③ ⟹ cross-rep m=4（維數 12）之秩【未定】：下界 3（乘積）、上界 9；禁以同 rep 類比推定。
```

## §二 機核表

```text
R0   機具重現                                                       PASS
U4a  3⊗3′ = 4⊕5，無單態（特徵標）⟹ 乘積障礙                          PASS
U1   cross-rep m=3 維數 = mult_4(Sym³5)+mult_5(Sym³5) = 3+3 = 6      PASS
U5   cross-rep m=4 維數 = 4+8 = 12                                 PASS
U2   顯式建構（315 未知數）維數 = 6，與特徵標一致                     PASS
U3   m=3 秩 6/1/2 ⟹ 關係 3/8/7                                     PASS
G1   cross-rep m=2 錨 = 3                                          PASS
U4b  乘積族只 3 個（η·Y），秩 ≤ 3 ⟹ 無法觸頂                          PASS
```

## §三 結構意義

```text
① cross-rep 之 m=3 一般方向只有 3 條關係（同 rep 4 條）⟹ 換 rep 亦令約束更薄。
② v₅ 軸之秩 1 ⟹ 8 條關係（與 R11 之最大值同）⟹ 兩夸克/兩輕子恰零 ⟹ 排除。
③ 乘積法之適用範圍由結構決定：
     同 rep（3⊗3 含單態）⟹ 乘積可用 ⟹ m=4 秩可定
     cross-rep（3⊗3′ 無單態）⟹ 乘積不可用 ⟹ m=4 秩未定
   呢條係【方法論邊界】，唔係計算失敗。
```

## §四 邊界

```text
① cross-rep m=4 之秩未定（下界 3、上界 9）；若要定，須直解 630 維不變子空間
   （成本 ≈ 數十分鐘以上，本輪未做）。
② 未計 cross-rep 之 m≥5。
③ 未計 lepton 混合（PMNS 另輪，docs 33/34）。
```
