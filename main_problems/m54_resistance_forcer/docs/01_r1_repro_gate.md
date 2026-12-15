# M54 docs/01 — R1 重現閘：O222 三條不變式之獨立重建

**腳本**：`scripts/01_force_invariants.py`（**9/9 PASS**）→ `data/01_force_invariants.json`、`logs/01_force_invariants.txt`
**日期**：2026-12-15
**閘來源**：`SESSION_START.md` §二（跑前寫死：A1／A4／A8 三項，任一項唔對 = 停手）

---

## §1 方法（零 import O222）

v10 O222 目錄非本 session 寫入範圍，**亦不得寄生**。全部由 `docs/02_evaluation_semantics.md`
§1.1–§1.2 之記載規格重建：

```text
Thunk      T = (gen, σ, ctx)   不可變三元組
force(T)   純函數 → 單值；值寫入 memo[key(T)]；memo 命中唔重算、唔加寫
值集       44 = N_d（mode 標籤 1..44），γ_n = 4sin²(πn/88)
ρ          環境相位 σ 用本 session 自有種子 "M54/R1/2026-12-15"
           （D1-a 只要求 σ 係固定確定性展開；σ 之具體值不帶結構信息）
```

## §2 結果（9/9 PASS）

| # | 檢定 | 判據 | 實測 |
|:--|:--|:--|:--|
| G1 | **A1** 純函數 | 1000× 同一三元組同值；memo 寫入 = 1 | value mode = 7；writes = 1 ✅ |
| G2 | A2 memo 一致 | 冷算 == memo 命中 | 兩表逐位相同 ✅ |
| G3 | A3 ctx 分離 | 換 ctx = 新 key；舊條目不動 | \|memo\| = 2 ✅ |
| G4 | **A4** 無後門 | 10⁴ 次交錯前後向 ⟹ 值集 = 44、memo = 44 | 44 / 44 ✅ |
| G5 | **A8** 負對照 | 人為多值 force ⟹ 單一三元組 5 值 ⟹ A1/A4 必拒 | 5 值；A1(broken)=False、A4(broken)=False ✅ |
| G6 | Σγ 精確 | 2·44 − 2·Σ_{n=1}^{44}cos(πn/44) = 88 + 2 | 90 EXACT ✅ |
| G7 | Σγ 數值 | 50 dps 獨立核 | 90.0（dev 1.71e−49）✅ |
| G8 | 值集相異 | γ_n（n = 1..44）兩兩相異 | 44 ✅ |
| G9 | 譜形同一 | 4sin²(πn/88) ≡ 2 − 2cos(πn/44) | max dev 5.35e−51 ✅ |

## §3 判讀

```text
① 三條不變式全部重建成功 ⟹ 閘開，可以入 RA 路線。
② 兩個必須記低之結構點（後面四輪全靠）：
   (a) memo 係【append-only ＋ 純函數】：值只依 key，寫入只增不減 ⟹ memo 內容 = 被查詢集合之函數。
   (b) A4 嘅「值集 = 44」係指【值集】，而 memo 條目 = 44 係指【飽和】：一旦 44 個 ctx 全 force
       過，之後任何次序、任何次數都零新寫入。
③ 本重建之 σ 與 O222 不同（seed 不同）而 A1/A4 判定不變 ⟹ 不變式不依賴 σ 之具體值（結構性質）。
```
