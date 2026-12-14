# M52 R15 預註冊 — cross-rep 高階：m=3 直解 ＋ m=4 之界（含結構障礙）

> 凍結時間：2026-12-14（跑之前）。承接 R11（cross-rep m=2：秩 3/1/2）與 R14（同 rep 之乘積法）。
> 範圍：cross-rep (3,3′;5;m)，單凝聚，A₅ 條件性。
> 本輪性質：**cross-rep 之高階**；並記錄一條結構障礙（乘積法喺 cross-rep 失效）。

---

## §一 問題（跑前寫死）

```text
R14 之乘積法（η·M_k、M_j M_k）能在同 rep 把秩推至上界。cross-rep 是否同樣可行？
問：
  (a) cross-rep m = 3 之空間維數與求值秩？（可直解：9×35 = 315 未知數）
  (b) cross-rep m = 4 之維數？（特徵標）乘積法可否用？
```

## §二 判準（凍結；全部可機核）

```text
U1  cross-rep m=3：維數 = Σ_r mult_r(Sym³5)·mult_r(3⊗3′)
    mult_r(3⊗3′) = {4:1, 5:1}（3⊗3′ = 4⊕5）
U2  cross-rep m=3：顯式建構（315 未知數、630 條約束）⟹ 維數須等於 U1 之特徵標值
U3  cross-rep m=3：求值秩（一般／v₅／v₃）⟹ 關係數 = 9 − 秩
U4  ★ 結構障礙：乘積法於 cross-rep 失效 —— 因 3′⊗3 之分解不含單態
    （3⊗3′ = 4⊕5 ⟹ 冇 1），故「Y·M 型」乘積唔係不變量；唯一可用乘積為 η·Y（3 個）。
    ⟹ cross-rep m=4 之秩無法用 R14 之法觸頂（下界最多 3）；明示為【未定】。
U5  cross-rep m=4 維數 = mult_4(Sym⁴5)·1 ＋ mult_5(Sym⁴5)·1 = 4 + 8 = 12（特徵標）
```

## §三 判詞規則

```text
V1  U2 與 U1 必須一致；不一致則報 blocker（禁改錨）。
V2  U4 之障礙必須以機核出示「3⊗3′ 之分解無單態」（特徵標或投影算子秩）方可寫入結論。
V3  cross-rep m=4 之秩【禁止】以「同 rep 已達上界」類比推定 —— 明示未定。
```

## §四 交付

```text
docs/31_r15_prereg.md → scripts/16_r15_crossrep_high.py → docs/32_r15_result.md
＋ data/16_r15_crossrep_high.json ＋ logs/16_r15_crossrep_high.txt
```
