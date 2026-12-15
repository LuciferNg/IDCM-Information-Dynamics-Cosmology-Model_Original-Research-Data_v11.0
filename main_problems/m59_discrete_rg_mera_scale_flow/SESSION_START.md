# M59 SESSION_START — 離散 RG／MERA 標度流

## §一 第一動作

```text
讀三檔後寫 docs/01_r1_prereg.md：
  1. m30_m0_scale_live_routes/final_result.md（A/D/C 死、ZK1–3 殘）
  2. m8_m0_fan_rederivation/01_problem_record.md（M₀ 之既有框架）
  3. 本目錄 01_problem_record.md §一
第一輪建議 Q1：先把「d_eff 由遞歸深度定義」寫成可執行遞歸（明確規則），
  再問佢給唔給出 log₁₀(M_Pl/M₀) ≈ 17–18。
```

## §二 已知陷阱

```text
① M₀ 之【絕對值】係單位 artifact（O38）；真缺口 = N_O38（無量綱）之比
   ⟹ 任何「推 M₀」之計算先要講清楚係推比值定推絕對值
② M30 已封 A/D/C ⟹ 唔可以重推同一批通道（禁區）
③ MERA 之 bond dimension 唔係自由參數時才可以做預言；否則只係加參數
④ 「分形 R」之遞歸深度 vs 標度：深度係整數，標度係連續 ⟹ 兩者之對應要明寫
```

## §三 環境

```text
/usr/bin/python3；PYTHONDONTWRITEBYTECODE=1；精確算術優先
大型遞歸先估成本再跑；timeout ≤ 600，>600 轉 background ＋ notify
```

## §四 邊界

```text
只做標度流／d_eff；唔做味譜；跨 M 更正走 register handoff
```

---

## §五 Session 記錄（2026-12-15，R1）— 判 🔴 negative，已閉合

```text
起手：讀 m30 final_result／m8 01_problem_record／本目錄 §一 ⟹ 寫 docs/01_r1_prereg.md（凍結）
閘：thread 147850 已登記（roots = m59 ＋ repo README ＋ problem_register ＋ ~/backups；
    read_roots = v11 ∪ v10；mode enforce）。活體 BLOCK 實錄：對 m58 sibling 寫入
    → `❌ session-write-gate BLOCKED WRITE … out_of_write_scope`
判詞：Q1 🔴（容量 2.895 dex／細化 L* = 34.284 ∉ ℤ／族 0-2,520／聯集 9.79 dex）
      Q2 🔴（χ 未唯一：{2,43,44,45,88}；cut-rank 非譜函數）
      Q3 🔴（缺口＝容量型，非標度；M₀ 維持 defect anchor）
水位：L1 74（01:15｜02:12｜03:5｜04:11｜05:12｜06:10｜07:9）／L2 23（09）／L3 25（08）
      ＝ 122 檢查 0 FAIL；data md5 兩輪逐位一致
關鍵新結果：sup_chain reach = span(88)/span(2) = 784.9646644423912（= 2.894850107 dex）
            N_need = 6.571718328e10 站｜D_need = 84.91510794 φ-步（= M26/M30 K_steps_composed）
            鏈譜 ≡ C₈₈ 環圖 Laplacian（Tr L^k 整數跡 8/8 核）
殘留：AB1（registry 1e−7 不一致 → note M8）｜AB2（樹深 33 來源未重核）｜AB3（重開監聽 N≥6.57e10）
交接：handoff → M30；close M59 verdict=falsified（見 scripts/10_register_sync.py 之 stdout）
```
