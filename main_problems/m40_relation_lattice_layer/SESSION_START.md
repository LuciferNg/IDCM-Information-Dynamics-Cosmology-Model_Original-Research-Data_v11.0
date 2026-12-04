# M40 SESSION_START — 關係格層（接手起點）

<!-- registry
pid:     M40
title:   關係格層：結構可否供質量之乘性關係（sum rule），而唔係數值比
state:   partial
verdict: -
flags:   opened-from-M36-M38; relation-lattice; round1-done
owner:   M40
created: 2026-12-04
updated: 2026-12-05
-->

> **狀態**：🟡 R1 首輪完（2026-12-04）。兩支皆空：M38-R3 已封、M₀ 型關係族無結構性命中。

## 一、一句話

> 三個「數值」路線（乘積譜／換載體／精確特徵值比）全封之後，**關係**（codimension-1 約束）係唯一唔受
> 111-bit 成本支配嘅預言形式。問：結構可否供 ≥1 條獨立乘性關係？

## 二、接手三件事（R2 輪，若調律者裁定續做）

1. 凍結非 M₀ 型關係族（`m_i m_j = C m_k`，`C ∈ {φ^n, γ_a/γ_b, 整數 n}`），逐族寫死 E 之計法；
2. 每族先算 `E = Σ min(1, 6σ/ln-range)`；**E ≥ 0.01 之族不得作證據**（跑前寫死）；
3. 只有 `dev/(3σ) ≤ 0.3` 且 `E ≤ 0.01` 者，才做樣本外第二關係。

## 三、陷阱

```
① 為命中而加常數 = 擬合（每加一族，E 必升；必須重算）
② 1% 命中零鑑別力（M36 coverage(1%) = 8/8）
③ M₀ 有兩義：本 M 用錨值 27.9009145112 MeV（M1 §八 T1）；O239 之 0.033331 MeV 不可混用
④ 差值／加性關係與 M26 §六（差值讀法）同型 ⟹ 先核該判詞再動
⑤ 任何 M38 已封之 𝔽-閉合結論不得重推
```

## 四、產物

```
scripts/01_relation_scan.py（8/8 PASS）｜data/01_relation_scan.json｜logs/01.txt
docs/（未開；首輪結果已寫入 01_problem_record §三）
```

## 五、本輪動手前須知

```
· scaffold 對 M-pid 唔適用（num_of 判 None ⟹ 當 theme pid ⟹ 建 v11-root/M40）；M 系列一律手建 main_problems/m40_*
· 本目錄 = 正典；v11-root/M40 係 scaffold 殘留（待清）
```