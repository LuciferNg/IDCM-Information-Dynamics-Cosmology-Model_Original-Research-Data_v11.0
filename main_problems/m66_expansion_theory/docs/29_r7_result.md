# M66 docs/29 — R7 結果（2026-12-31）：transport／cascade 層 5/5 PASS

> 腳本 `scripts/11_r7_cascade.py`（dps=60）→ `data/11_r7_cascade.json`｜`logs/11_r7_cascade.txt`
> 判據見 `docs/28_r7_prereg.md`

## §一 兩層各做到乜

```text
【transport 層（O169 第六輪，已導）】
  ω = μ² = 2；k_n = μ² cosθ_n；m_n = μ² sinθ_n（θ_n = πn/88）
  ⟹ ω² = k² + m_n² 精確（n=1..44，max dev 6e−61）；v_g = k/ω = cosθ_n；sec = ω/k = 1/cosθ_n；m_n² = γ_n
  ⟹ a = ⟨γ⟩_odd/μ² = 1（Σγ_odd = 44 = N_d；γ₄₄ = 4 = 2μ²）
  ⟹ **transport 層冇 m ∈ {5,6,7}** —— 佢只給「完整介質響應」⟨sec⟩ 同斜率 a=1

【cascade 層】
  f = 1 − 4^{−mℓ} = 1 − x^m，x = 4^{−ℓ} = ω_obs/ω_emit
  ⟹ f = (1−x)·Σ_{j=0}^{m−1} x^j（精確，max dev 1.6e−61；m=5,6,7 × 7 個 z）
  ⟹ 權重 w_j = (1−x)·x^j ≥ 0，Σ w_j = f；z=0.3, m=6：⟨j⟩ = 1.765
  ⟹ 讀法：**m = cascade depth（幾何級數之項數／穿透層數）** — 形式已定，m 未定
```

## §二 為何 m 仍未定（P5：Tier-A 候選歧義）

```text
框架整數池（≤2 運算）:
  m=5：10 式（F5、L4−mu2、F7−L6、B−Ngen2 …）
  m=6：11 式（2N_gen、N_gen!、L4−1、B+Ngen−1、L5−F5、F6−mu2 …）
  m=7：10 式（L4、N_gen+B、F5+mu2、B2−Ngen2 …）
⟹ 三值各有 ~10 條 Tier-A 式 ⟹ **冇唯一強制**；「cascade depth=2N_gen」係其中之一（Z₂ 倍增 2×N_gen=6），
   但唔可以靠整數身份排他選定
```

## §三 判

```text
⑥ m：🟡 不變 — 數據門檻（σ_m = 2.004 ⟹ 需 σ_E ≈ 0.25–0.33% @z≈0.2）
transport 層：🟢 已絕（a=1、⟨sec⟩、v_g=cosθ 全機核）；對 m 無鑑別力
cascade 層：新形式讀法 — f 係 m 項幾何級數，m = depth；「為何 depth=6」無結構強制
下一步（若繼續）：立「cascade 動力學模型」（每層 4^{−ℓ} 衰減 × m 階）—— 仍未被語料提供
```
