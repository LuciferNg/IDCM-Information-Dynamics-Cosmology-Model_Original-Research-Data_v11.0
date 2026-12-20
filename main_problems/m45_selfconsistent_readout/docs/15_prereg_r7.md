# M45 docs/15 — R7 預註冊（跑前凍結）：主張帳（claim ledger）＋ 𝒦 之 null

**觸發** 調律者 2026-12-10「繼續」｜**圍欄** 零 handoff
**前探查** 已跑一次性探針（/tmp/r7.py）：null mean 2.109、sd 5.044、z(obs) = −0.432、P = 0.315。**非盲測**。

---

## §1 本輪兩事

```
Q1 R6 之「𝒦 ≈ 0（環淨貢獻）」係恆等式（tautology）？係巧合？定係典型值？
   ⟹ 以 null 分佈判定（random masses，log-uniform 於窗，最近模＋碰撞貪心）
Q2 R1–R6 之頭條主張，逐條分類：恆等式／界／精確組合／統計／撤回／算術
   ⟹ 產生「證據集」，令後續引用唔會把帳面當證據
```

---

## §2 定義（凍結）

```
D1 分類：IDENTITY（恆等式，殘差 < 1e−30）｜BOUND（嚴格界，附上界證明）｜
        EXACT（有限組合精確最優）｜STAT（統計，須附 null）｜ARITH（算術，附容差）｜RETRACTED（已撤回）
D2 𝒦 = Σ_f log₂γ_(n_f)；null：9 個 log-uniform 隨機質量，最近模＋碰撞貪心指派，2×10⁵ 抽
D3 證據集 = {IDENTITY, BOUND, EXACT, STAT}；ARITH 只作簿記；RETRACTED 不得引用
```

---

## §3 預言（寫死）

```
P1 null：mean ≈ 2.11、sd ≈ 5.04 ⟹ z(obs) ≈ −0.43、P(𝒦 ≤ obs) ≈ 0.32
   ⟹ 𝒦 ≈ 0 係【典型值】（|z| < 1），非恆等式、非巧合
P2 帳本條目 ≥ 12，覆蓋 R1–R6
P3 每條 IDENTITY 之殘差 < 1e−30（本輪重核 3 條：配對、n(γ_k)=k、bottleneck）
P4 RETRACTED 至少含 2 條（R4 §5 輕扇區結構性；R3 盈餘之「資源」讀法）
P5 證據集與 RETRACTED 集不相交
```

---

## §4 判準（PASS／FAIL）

```
C1 |z| < 2（𝒦 屬典型）
C2 帳本 ≥ 12 條且覆蓋 R1–R6
C3 重核 3 條 IDENTITY 全部殘差 < 1e−30
C4 RETRACTED ≥ 2
C5 證據集 ∩ RETRACTED = ∅
C6 零 handoff
```

---

## §5 唔做

```
- 唔改任何前輪原文（只 append）
- 唔重算已封之域；唔引入新常數；唔向外發任何問題
```

---

## §6 交付

```
docs/15_prereg_r7.md（本檔）｜scripts/12_r7_audit.py｜data/12_r7_audit.json
logs/12_stdout.txt｜docs/16_r7_result.md｜final_result.md append §R7｜register reopen→close
```