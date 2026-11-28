# M31 SESSION_START — 記錄層級審計（audit-only）

<!-- registry
pid:     M31
title:   記錄層級審計：三層標註／§二十四 措辭／三層 λ 搬字
state:   closed
verdict: closed
flags:   opened-only; no-derivation; audit-only
owner:   M31
created: 2026-11-27
prereq:  M14 §三十七／§三十五／§四十八
source:  調律者 2026-11-27「各自分派到新M另開session執行」
-->

> **狀態**: ⚪ 已註冊、未開推（audit-only）

## 一、只做三件事

```
① 三類量（路徑 32.9260%｜簽名 0.02783566894238831｜聚合 17 值）之層級標註全庫掃
② §二十四「88 = 44⊕44」措辭 → 原文處 append-only 附註
③ 三層 λ（2/123｜1.4635254915624211362｜0.03125）搬字掃描
```

## 二、硬規

```
✗ 不改原文（只加附註）｜✗ 不改數字／結論｜✗ 寫他 M 檔案
```

## 三、交付

```
掃描表（檔 × 命中 × 層級標註狀態）＋ 附註 diff ＋ register note
```

---

## 四、完成節（2026-11-28；append-only；§一–§三 原文不動）

```
① 三類量層級標註全庫掃   → docs/02 §二｜T1 FAIL（md 8 處；簽名層 0）
② §二十四 措辭附註       → docs/03 D1（+12 行 insert-only）；T2 FAIL（原文處本無附註）
③ 三層 λ 搬字掃描        → docs/02 §四｜T3 局部 FAIL（搬字 0；§48.2 括號跨層恆等誤標 1）
＋ S4（M26 入向 handoff）→ γ 記法 /88 vs /90｜T4 FAIL（md 11 處）
```

- 腳本 `scripts/01–04` 全 EXIT 0：掃描 77+359+2459 命中（語料 v2：本 M 全目錄排除）；逐命中裁定 61 項，md 需附註 20 項全覆蓋（0 missing／0 extra）。
- 精確核 23 項（`data/02_exact_identities.json`）；三項結構級副產物 F1／F2／F3 見 `01_problem_record §10.3`。
- 附註 diff 7 份全 **insert-only**（反向還原 PASS）；**本 M 未寫入任何他 M 檔案**，全部經 register handoff 發還。
- register：`close verdict=closed`＋handoff → M14／M26／M28；note → M26（回覆入向）／M29（informational）。
