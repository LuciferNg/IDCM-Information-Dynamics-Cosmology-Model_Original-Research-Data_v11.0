# M45 docs/11 — R5 預註冊（跑前凍結）：輕扇區對齊之 look-elsewhere 核（自我否證）

**觸發** 調律者 2026-12-10「繼續」｜**圍欄** 零 handoff
**前探查** 已跑一次性探針（/tmp/r5.py）；下列預言為其結果之正式化。**本輪非盲測**。

**要核之靶**：R4 §5「輕扇區 C_f ≡ 1（≤10%）⟹ 環讀出在輕扇區係**結構性**」。
疑點：44 個模擠在 2.9 個十倍頻（ln 6.6656）之內 ⟹ 任何 `x < 4` 都必然貼近某模 ⟹ 須先核 null。

---

## §1 定義（凍結）

```
S1 模之對數密度 D = 44 / ln(γ_max/γ_1) = 6.6007 個/ln（15.21 個/十倍頻）
S2 三種先驗（互斥，須並列）：
   a 全窗 log-uniform：x ∈ [x_e, x_t]，ln 長度 12.7306
   b 條件 x<4 log-uniform：x ∈ [γ_1, γ_max]，ln 長度 6.6656
   c x 均勻（線性）：總模覆蓋長度 2εΣγ = 2ε·90
S3 P(ε) = min(1, N_mode·ln((1+ε)/(1−ε)) / L)   （a、b）；P(ε) = min(1, 2εΣγ/(x_t−x_e))（c）
S4 k_eff = 8·log₂(1/dev)；null 期望：d ~ U[0, a]，a = 1/(2D) ⟹ mean = 8(log₂(1/a)+1/ln2)
```

---

## §2 預言（寫死）

```
P1 P_cond(e) = 1（ε=11.15% ⟹ 條件下必然）
P2 聯合（輕五）三先驗：全窗 6.19e−4｜條件 1.008e−2｜x 均勻 8.10e−16 ⟹ 相差 ≥ 6 級
P3 look-elsewhere ×533：條件先驗 ⟹ 有效 P ≈ 5.37 ≥ 1 ⟹ 無證據
P4 觀測平均 k_eff（輕五）= 39.41 bit；null mean = 41.3｜null median = 37.8 ⟹ 差 < 10%
P5 P(恰 5/9 味喺 x<4) = 0.189 ⟹ 不顯著
P6 保留項（X_min、𝒞_or、Σlog₂C_f）皆恆等式／界，與先驗無關
```

---

## §3 判準（PASS／FAIL）

```
C1 P1 成立（條件下 e 之 11% 為必然）
C2 P2 成立（三先驗 ≥ 6 級 ⟹ 推論由先驗主導）
C3 P3 成立（校後有效 P ≥ 1 ⟹ 對齊無證據）
C4 P4 成立（|觀測 − null| / null ≤ 10% ⟹ 零超額資訊）
C5 P5 成立（≥ 0.1 ⟹ 「5 味在 4 之下」不顯著）
C6 P6 成立（保留項不依賴先驗）
```

若 C2–C4 全成立 ⟹ **R4 §5 之「結構性」措辭撤回**；R3 之「盈餘 168.7 bit」降為
「描述（achieved accuracy）、非資源（available information）」。

---

## §4 唔做

```
- 唔改 R1–R4 之原文（只 append 註記）
- 唔引入新常數；唔作任何跨扇區聯繫
- 唔向外發任何問題
```

---

## §5 交付

```
docs/11_prereg_r5.md（本檔）｜scripts/10_r5_alignment_null.py｜data/10_r5_alignment_null.json
logs/10_stdout.txt｜docs/12_r5_result.md｜final_result.md append §R5（附撤回註）｜register reopen→close
```