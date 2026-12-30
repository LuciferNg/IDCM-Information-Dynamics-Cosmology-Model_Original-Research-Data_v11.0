# M43 SESSION_START — 秩1嵌入層（只開不推）

<!-- registry
pid:     M43
title:   秩1嵌入層：由 𝒯 生座標／嵌入場 e（秩1），使拉回度量達 6 函數×4 變量並重現 L4 之 34/34
state:   closed
verdict: falsified
flags:   open-only; rank1-minimal-input; l3-gap-owner-candidate; nashed-embedding-kill-route
owner:   M43
created: 2026-12-08
updated: 2026-12-10
prereq:  M42（closed）、M6／M8（dof 帳）
source:  調律者 2026-12-08「開新Μ，在新session推，有關於IDCM現時明確缺失的環節」
-->

## §一 狀態：**只開不推**

本 session **冇**執行任何推導：`scripts/`、`docs/`、`data/` 全空。三件套已寫定，問題、約束、kill conditions、預註冊測試全部凍結。

## §二 接手起點（新 session 由此開始）

1. `01_problem_record.md` §一（一句問題）→ §二（為何係秩1）→ §四（凍結約束 F1–F5）→ §五（K1–K5）。
2. 前置只需讀三處：M42 `docs/08`（K6–K8 之量化）、M6 `final_result`（dof=1 帳）、O86（v10，L4 作用量與 FLRW 投影度規；**只讀**）。
3. **唔准**重推 K1–K8；全部有出處。

## §三 第一個動作（建議，非強制）

```
先跑 T1（秩階梯）與 T2（維數核對）—— 兩者都係純代數／表示論，可在半日內定生死：
  T2 若證明「任何 𝒯-內生秩1場之 g mod Diff ≤ 1」 ⟹ 直接判 FALSIFIED，唔需要碰 L4
  T1 若只複核已知，則價值在於把「秩1 必要性」升為本 M 之定理（現時只係 M42 之觀察）
```

## §四 禁區（逐字，不可放寬）

```
Z1 禁以 g／∇／R 為輸入（循環；違秩相加）          Z2 禁事後放寬 F1–F5／K1–K5
Z3 禁新常數後自稱零參數                          Z4 禁跨版本推送（v11 ↛ v10）
Z5 禁把「FLRW 切片可導出」當「L3 已關」            Z6 禁改上游已註冊數值以遷就候選
```

## §五 五處分工

| 檔 | 角色 |
|:--|:--|
| `01_problem_record.md` | 問題＋約束＋kill＋預註冊測試（凍結） |
| `SESSION_START.md` | 本檔：接手／首動作／禁區 |
| `README.md` | 對外一頁 |
| `final_result.md` | **推導 session 才建**（現時不存在，禁止預先寫結論） |
| `problem_register/` | 生命週期（現時 `registered`） |

## §六 交接邊界

- 缺口陳述之原主 = v10 `o221`；本 M **只讀引證**，所有權不變，`v11 → v10` 推送被 register 硬拒。
- `L4` 數值（`Λ_eff = 41/60` 等）與 o86 之 FLRW ansatz 屬上游，**零改動**（T4）。
- 若判 TRUE，須在 v11 內完成：`o86` 之 ansatz 降為定理（推導鏈寫在本 M，不寫 o86）。
- 若判 FALSIFIED，須寫明觸發之 K，並把「場 = 外部輸入」升為 no-go 候選（僅 register 記錄，不外推）。