#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 記錄收尾（一次性）：三檔 registry block 同步 ＋ 逐輪索引 ＋ Session 記錄。
append-only：只加新節，不改舊節正文；block 之 state/verdict/updated 為 register 鏡像（必須同步）。
"""
import re
from pathlib import Path

D = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")

# ── 1. registry block 同步（state/verdict/updated）──────────────────────
for fn in ["01_problem_record.md", "SESSION_START.md", "README.md"]:
    p = D / fn
    t = p.read_text()
    t2 = t.replace("state:   registered", "state:   closed", 1)
    t2 = t2.replace("verdict: -", "verdict: negative", 1)
    t2 = t2.replace("updated: 2026-12-12", "updated: 2026-12-13", 1)
    assert t2 != t, fn
    p.write_text(t2)
    print("block synced:", fn)

# ── 2. 01_problem_record.md 加 §十（逐輪索引）──────────────────────────
p = D / "01_problem_record.md"
t = p.read_text()
assert t.rstrip().endswith("```"), "尾端結構不如預期"
t += """
---

## §十 推導時序索引（append-only；本節由執行 session 加，不改 §一–§九）

```text
# 日期        輪  主題                                   產物                                   機核
1 2026-12-13  R1  Q0 計數閘                               docs/01,02｜data/01｜logs/01            18/18
2 2026-12-13  R2  Q1 結構導出（F7 結構部分）              docs/03,04｜data/02｜logs/02            19/19
3 2026-12-13  R3  Q2/Q3 固定點存在性與預言力              docs/05,06｜data/03｜logs/03            15/15
4 2026-12-13  R4  Q4 判死＋分界＋總帳                     docs/07,08｜final_result.md             —
```

### 逐輪一句

```text
R1  T_v3 秩 3／T_v5 秩 2（M50 回歸）；★ T_v3、T_v5 對 Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u 全部不封閉
    ⟹ M50 之「每扇區 3 參數」唔係輻射不變量；封閉點集 0 維；解集維數 1 維（紋理）／7 維（全空間）
R2  四異常 0；上/下頂點只有 hypercharge 可分辨；ansatz 基底 {Y_u²,Y_d²,1} 完備；雙序不敏感
    ★★ 二分定理：固定點 ⟹ Y_u†Y_u − Y_d†Y_d = κ·1（a≠b）或無固定點（a=b）
    係數 a/b/Yukawa-4/g₁² 未導出 ⟹ K1 觸發 ⟹ 數值分支停（結構分支不受影響）
R3  SU(3) b₀b₁=182>0 ⟹ 精確 IRFP 不存在（約定無關）；SU(2) α*/π=76/35（M50 回歸、非微擾）
    PDG：6 配對全敗（最佳離散 1.85e4，m_t 跑動值重算 1.64e4）；|V_us|=0.225 否證 V_CKM=1
    ⟹ K4 三條件全不成立 ⟹ 層三不解封
R4  死路清單 4 條、殘餘 4 條（MT1–MT4）、靜態五重 no-go ＋ 本 M 動力學 no-go 之分界
```

### 更正（本節自身，append-only）

```text
① R1 兩次 FAIL、R2 一次 FAIL 皆為【檢查式/期望值】錯，非理論結果；原始產物凍結為
   `data/01_r1_q0_count.run{1,2}_FROZEN.json`、`logs/...run{1,2}_FROZEN.txt`、
   `data/02_r2_q1_structure.run1_FROZEN.json`、`logs/02_r2_q1_structure.run1_FROZEN.txt`。
② R1 預註冊外之假設「對角子族平方封閉」→ 機核否證（docs/02 §二 G3.f），原樣保留。
```
"""
p.write_text(t)
print("appended §十 to 01_problem_record.md")

# ── 3. SESSION_START.md 加 Session 記錄（append 檔尾）──────────────────
p = D / "SESSION_START.md"
t = p.read_text()
t += """
---

## §八 Session 記錄（2026-12-13，承接 session；append-only）

```text
範圍：M51 由「只開不推」推到收案。三輪真跑，52/52 PASS（R1 18、R2 19、R3 15），全部 EXIT=0。

閘：本 thread 已登記 scope（roots = m51 目錄 ＋ problem_register ＋ ~/backups；
    read_roots = v11 ∪ v10）。活體 BLOCK 證據：對 m50 目錄寫入 → ❌ BLOCKED WRITE out_of_write_scope。
    全程未執行任何 git 命令。

判詞：🔴 negative。
  ① 精確紅外固定點不存在（SU(3) b₀b₁ = 182 > 0，約定無關）
  ② 固定點之兩條獨立後果（上/下平方譜差單一常數；V_CKM = 1）皆被 PDG 以 1e4 級否證
  ③ 解集正維（1 維／7 維）⟹ K5：無擇解原則
  ⟹ K4 三條件全不成立 ⟹ 層三仍為輸入。

副產物：
  · T-M51（可移植）：1-loop Yukawa 固定點 ⟹ 上/下譜近簡併 ＋ V_CKM = 1
  · T-M51b：M50 之 Yukawa 紋理唔係輻射不變量（四種 1-loop 項結構全出界）

F7 殘留（明示）：係數 a/b、Yukawa-4 歸一化、g₁² 係數、κ 數值【未導出】
  ⟹ 依 K1 停數值分支；結構分支（二分定理）不受影響，判詞不依賴係數
  ⟹ 重開條件：需要 κ 數值或 quasi-IRFP 定量吸引強度時，先補 F7（殘餘 MT1）

下一步（承接者）：
  · 本 M 已 close（negative），殘餘 MT1–MT4 見 final_result.md
  · 質量譜數值層：靜態五重 no-go ＋ 動力學 no-go ⟹ v11 內部無路線；三類可能方向見 docs/08 §五
```
"""
p.write_text(t)
print("appended §八 to SESSION_START.md")
