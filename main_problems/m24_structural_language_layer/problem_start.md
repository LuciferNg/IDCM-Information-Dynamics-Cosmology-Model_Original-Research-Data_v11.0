# M24 — problem_start（開題卡）

<!-- registry
pid:     M24
title:   結構語言層：分次標籤代數（L2）／上同調-Hodge 函子（L1）／測度傳輸層（L3）＋ count-identity 元語言 —— 建構或否證
state:   partial
verdict: partial
owner:   M24
created: 2026-11-20
opened:  2026-11-22（首輪）
card:    2026-12-03（本卡為八步協定之四件套成員；內容係開題陳述，**不含**推導記錄）
-->

> **本檔之角色**：八步協定所稱 `problem_start.md`。
> 本 M 之**完整記錄**在 `01_problem_record.md`（§〇–§二十六）；本卡只載「開題陳述 ＋ 邊界 ＋ 入口」，
> 以避免兩處正文並存而生漂移。任何數字／判詞以 `01_problem_record.md` 及各 `docs/NN` 為準。

## §1 問題（開題原文，2026-11-20）

```
「（框架）欠缺什麼機制和什麼語言？」
⟹ M21 已把「缺什麼」定位為三類機制 ＋ 三層語言 ＋ 一層元語言（M21 docs/09 §5）。
⟹ 本 M = 建構（或舉證不可能）該三層語言 ＋ 元語言：
     L2 單一分次標籤代數
     L1 上同調／Hodge 函子
     L3 測度傳輸層（cf. v10 O210 docs/11 之測度層永久 no-go）
     L0 count-identity 元語言（S1–S4 判準）
```

## §2 邊界（fence）

```
· M21 擁有**數字**（N_d = 44、h11 = 36、h21 = 98、N₂ = 16）；本 M 擁有**語言**（函子／判準）。
· 本 M 不重推他 O／M 之數；跨 O 數字只作測試用例。
· 四層判詞（L0–L3）為本 M 之交付；數字之所有權不因判詞而轉移。
```

## §3 入口（prereq，只讀）

```
M21（AB1–AB4 測試用例）｜v10 O210 docs/11（測度層 no-go）｜v10 O211（h11/h21 零輸入）
M22（BR1′–BR1‴）｜M16／M6（dof = 0／1）
```

## §4 交付狀態（快照，2026-12-05 更新；第四十一輪）

```
L0 count-identity 元語言  ✅ 建成（校準 10/10、盲測 3/3、壓力測試）
L1 Hodge 函子            🔴 否證（三支死因：①數學死 ②不可選定之 8 ③選取非典範〔仿射層亦無 36/98/134 之典範維數〕）
L2 單一分次標籤代數        🔴 否證（三數跨兩系統，交集只餘 16）
L3 測度傳輸層            🟡 收窄（範疇相依；仿射範疇存活模式皆 11 之倍數 = L₅）

水位：scripts 47（00–46）｜docs 54（00–53）｜data 47｜logs 47 ＋ 1 元檔
      ledger 271 PASS / 0 FAIL｜audit-verify 10/10（A1–A10）｜register state = partial
      （L1 已由 M39 之 Π no-go 升為「𝒞 內條件式 no-go」，見 docs/53）
```

## §5 入口索引

```
全程記錄     01_problem_record.md（§〇 歸屬審計 … §二十六 第十五輪八步）
逐輪摘要     SESSION_START.md
交付摘要     final_result.md
腳本↔文檔    docs/29_script_doc_index.md
```