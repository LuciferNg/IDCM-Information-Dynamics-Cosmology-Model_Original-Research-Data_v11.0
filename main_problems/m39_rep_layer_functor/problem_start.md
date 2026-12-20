# M39 — problem_start（開題卡）

<!-- registry
pid: M39 | state: partial | verdict: partial | owner: M39 | created: 2026-12-03 | card: 2026-12-04
title: 表示層 → Hodge 跨層算子（命題 Π）：存在零參數 F 給出 (h11, h21) = (36, 98) 且 2B = 2×4，或證明不存在
-->

> 本檔＝八步協定之 `problem_start.md`。**正文**在 `01_problem_record.md`（§〇–§八）；本卡只載開題陳述／邊界／入口／快照。
> 任何數字與判詞以 `01_problem_record.md` 及各 `docs/NN` 為準（本卡不含推導記錄）。

## §1 問題 ＋ 邊界

```
存在零參數跨層算子 F : A₅-Mod → Hodge，使 F(V) = (36, 98)（V = 1⊕3⊕3′⊕4⊕5），
且 2B = m(Λ²V) = 8 = Π_sign ⊗ Π_branch（Π_sign = 2 由 88-cycle 二部性固定；Π_branch = dim V₄ 待證）。
邊界：本 M 擁有算子存在性；數字所有權屬 M21／M24，Hodge 指派屬 v10 O211（只讀，不推送）。
判準：P1 零參數｜P2 免選擇｜P3 dof 檢定｜P4 樣本外｜P5 no-go 附 𝒞 邊界＋逃生口｜P6 禁重推 M24 C1–C9。
禁區：四數算術定 2B／塊和宇宙作判準（C6）／0 命中作否定（C7）／φ 冪擬合。
```

## §2 入口（只讀）

```
M24 docs/51（甲乙丙丁）、docs/45（dof）、docs/40、docs/47、docs/48、docs/36 §六｜M21 docs/30 §2
M34（A₅ 不可作用於鏈）｜M37（分次層，已 close）｜v10 O211（h11/h21 指派，只讀）
```

## §3 交付狀態（快照 2026-12-04）

```
H1 🟡 死於「須揀」：正典 (p,q) = (5, 32, 11) ≠ (36, 98, 1)；36@n2 = 19 同構類、98@n3 = **6 類** ⟹ **6.83 bit**；End_{GL} = 1 ⟹ 無自然選擇（N3 判死）
H2 🔴 死（結構級）：dim Hom_{A₅}(M, X) ∈ {0, 64}；A₅ 單 ⟹ sign 標籤無 A₅-內容
H3 ✅ 立：𝒞 邊界 ＋ 三逃生口
N2 ✅ 等型聯集 canonical（自然冪等，三模）｜N5 🟡 換載體 242 族 (36,98,1) 0 命中（陽性 11）
水位：scripts 12（01–12）＋90＋99｜docs 16｜data 13｜ledger 78/89｜audit 12/12｜register partial、待承接 0
```

## §4 索引

```
全程 01_problem_record.md｜摘要 SESSION_START.md｜交付 final_result.md
清冊 docs/06｜審計 docs/07｜殘留 docs/08｜第四輪 docs/09–10
```