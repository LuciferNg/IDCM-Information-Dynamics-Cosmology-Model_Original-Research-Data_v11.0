# M45 docs/07 — R3 預註冊（跑前凍結）：讀出有效 bit 之分解（殘項定位）

**觸發** 調律者 2026-12-10「因為是本題目是有公設前題假定，handoff 至任何一個 M 都會構成推導污染，
所以繼續在 M45 內所有推導，不向外發還任何問題」。

**圍欄（硬）**

```
① 零 handoff：本 M register 之 handoff 事件數 = 0（已核，歷史亦為 0）
② 原本應發還之殘項（C_f 結構、dof 帳、容量帳、跨載體供給），全部在本 M 內自答；
   自答不能者，明示為「本 M 圍欄外」而非交接
③ 前題（PDG 九質量表、M₀ 錨、γ 譜）標為本題公設，不作為他 M 之前提外流
```

---

## §1 定義（凍結）

```
D1 讀出有效 bit  k_eff(dev) = 8·log₂(1/dev)          （8 = 9 味 − 1 錨；與 R2 覆蓋界同慣例）
D2 每味需求      1% ⟹ k_req = 8·log₂(1/0.02) / 8 = 5.64386 bit/味（覆蓋慣例）
                 另列保守慣例 6.64386 bit/味（1 bit/味）
D3 盈餘／赤字    surplus_f = k_eff,f − k_req（>0 為盈餘）；deficit_f = k_req − k_eff,f（>0 為赤字）
D4 重加權算子    重味所需乘性因子 C_f = x_f/γ_max；其 bit 含量 log₂C_f（此即「重新分配」之成本）
```

判：若 D3 之赤字總額 與 D4 之重加權 bit 總額 互相吻合（±20%），則殘項**被定位為重加權算子**
（而非「結構不足」）——此為本輪之主判準。

---

## §2 預言（寫死）

```
P1 五輕味（e,u,d,s,μ）之 k_eff 全部 ≥ 25 bit
P2 四重味（c,τ,b,t）之 k_eff 全部 ≤ 1.1 bit
P3 輕扇區盈餘總額 ≥ 150 bit；重扇區赤字總額 ∈ [18, 26] bit
P4 Σ_{heavy} log₂C_f ∈ [20, 26] bit，且與 P3 赤字之差 ≤ 20%
P5 不均衡比（盈餘/赤字）≥ 6
P6 由 P1–P5 ⟹ 判詞：殘項 = 重加權算子（重量 20–26 bit），非結構短缺
```

---

## §3 判準（PASS／FAIL）

```
C1 k_eff 由重新計算之 min-sum 指派 dev 導出（不硬編碼）
C2 P1 成立（五輕味 k_eff ≥ 25）
C3 P2 成立（四重味 k_eff ≤ 1.1）
C4 P3 成立（盈餘 ≥ 150；赤字 ∈ [18, 26]）
C5 P4 成立（兩獨立量吻合 ≤ 20%）
C6 P5 成立（比 ≥ 6）
C7 零 handoff（register 事件核）
```

---

## §4 唔做

```
- 唔引入未註冊常數；唔擬合；C_f 只作「重加權」之算子記號，唔賦予結構身份
- 唔判非質量扇區
- 唔向外發任何問題（含 register handoff／note 之交接口吻）
```

---

## §5 交付

```
scripts/08_r3_effective_bits.py｜data/08_r3_effective_bits.json｜logs/08_stdout.txt
docs/08_r3_result.md｜final_result.md append §R3｜register progress → close（verdict=falsified，零 handoff）
```