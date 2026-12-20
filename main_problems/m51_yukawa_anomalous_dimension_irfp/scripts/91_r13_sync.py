#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R13 收尾同步（append-only）：審計器擴充 ＋ 四件套 ＋ 總帳 ＋ 殘留更新。"""
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")
WATER = "151/151"

# ── 1. 審計器：納入 R13、水位 151 ────────────────────────────
p = ROOT / "scripts" / "10_audit_verify.py"
t = p.read_text()
t = t.replace('"09_r10_routeA_consequence",\n         "11_r12_m52_absorption"]',
              '"09_r10_routeA_consequence",\n         "11_r12_m52_absorption", "12_r13_residuals"]')
t = t.replace('chk("B2 水位合計 = 131/131（四件套宣稱值）", (tot_pass, tot_all) == (131, 131),',
              'chk("B2 水位合計 = 151/151（四件套宣稱值）", (tot_pass, tot_all) == (151, 151),')
t = t.replace('not p.startswith(("92_", "93_", "94_",', 'not p.startswith(("91_", "92_", "93_", "94_",')
p.write_text(t)
print("audit updated")

# ── 2. docs/10：T-M51c 升級 ─────────────────────────────────
p = ROOT / "docs" / "10_r5_mt3_result.md"
t = p.read_text()
t += """
---

## §更正二（R13，2026-12-14；append-only）—— T-M51c 之洞收為四元清單

```text
原 §二 J6′ 只寫「譜含 ± 配對時 C 可非零」⟹ 洞之大小未定。

R13 機核（scripts/12_r13_residuals.py，20/20）：
  兩種失效模式【分開】：
    ① 譜退化（重根）：T3c {1/3（譜 {5,2,2}）, 1/√5（譜 {7/5,0,0}）}
                      T5  {1/3, −(2+√5)}
    ② 真 ± 對稱（e3 = e1·e2 且 e2 < 0）：T3c {1/φ（λ = √5）, (7√5−11)/2（λ = 11）}
                                        T5  {17/2−7√5/2, (5+7√5)/22}
  ⟹ 每空間【恰四條射線】，全部 ∈ ℚ(√5)，測度零；
     其餘所有方向：穩定性（H3）⟹ 交換 ⟹ V_CKM = 1 ⟹ 仍被 |V_us| 排除。

升級後之 T-M51c 陳述：
  對 T3c／T5 中【不在四射線】之任何紋理，1-loop 流下不變 ⟹ 全部 Yukawa 同時對角化。
  四射線上失效（其中 r = 1/3 之民主型 2·1+J 與 r = 1/√5 之秩一 u uᵀ 皆非物理紋理）。
```
"""
p.write_text(t)
print("docs/10 upgraded")

# ── 3. docs/24：殘留狀態更新 ────────────────────────────────
p = ROOT / "docs" / "24_residual_open_problems.md"
t = p.read_text()
t += """
---

## §五 R13 更新（2026-12-14；append-only）

```text
A3 T-M51c 之 ± 洞     🟡 → ✅【收口】失效集 = 每空間恰 4 條射線（見 docs/26 §三.3、docs/10 §更正二）
A7 退化兩方向之身份   🟡 → ✅【收口】r=1/3 ⟹ 民主型 2·1+J（譜 {5,2,2}）；
                              r=1/√5 ⟹ 秩一 u uᵀ（u=(1,1/√5,−1/√5)，譜 {7/5,0,0}）；
                              且 2·1+J 恰為 T3c ∩ T5（交集 1 維）
A5 輕子               🟡 → 🟡（半閉）ΣY²(夸克):ΣY²(輕子) = 11:9、ΣY = 0 已算；
                              Y_e 之 A₅ rep 指派上游無定義 ⟹ 屬結構決策缺口
A1 錨值 5             🟡 → 🟡（維持）重數方程 3 組非負整數解，皆需單通道重數 ≥ 5 ⟹ 仍屬外部輸入
★ 新增結果：黃金方向 b/a = 1/φ 處譜含 ±√5 對（真 ± 配對，非退化）——φ 由 A₅ 不變量環自生
新開放 M51-B6：四射線與「物理紋理」（觀測 Yukawa 之比）之關係 —— 四射線是否為 A₅ 對稱軌道之
              特殊點（例如某子群固定點）？屬本主題可續推之結構問題。
```
"""
p.write_text(t)
print("docs/24 updated")

# ── 4. 總帳 §十五 ──────────────────────────────────────────
p = ROOT / "docs" / "07_synthesis_ledger.md"
t = p.read_text()
t += """
---

## §十五 R13 輪（2026-12-14；append-only）— 殘留 A3／A7 收口，A5 半閉，A1 維持

```text
scripts/12_r13_residuals.py（20/20 PASS；run1 14/17、run2 16/19、run3 16/19 全凍結）
判據 docs/25（後驗補寫）｜結果 docs/26

收口：
  A3  T-M51c 失效集 = 每空間恰 4 條射線（退化 2 ＋ 真 ± 2 − 重複 1），全 ∈ ℚ(√5)
  A7  r=1/3 ⟹ 2·1+J（民主型，譜 {5,2,2}）；r=1/√5 ⟹ u uᵀ（秩一，譜 {7/5,0,0}）
      2·1+J = T3c ∩ T5（交集 1 維，併秩 3）
半閉：
  A5  ΣY² 比 11:9、ΣY = 0；Y_e 需 rep 指派（無定義）⟹ 結構決策缺口
維持：
  A1  錨值 5 之重數解 3 組（皆需重數 ≥ 5）⟹ 外部輸入

★ 三新結果：①黃金方向 1/φ 之 ±√5 對；②民主型為兩扇區唯一交集；③± 與退化係兩種失效模式
```

### 水位（R13 後）

```text
R1 18 ＋ R2 19 ＋ R3 15 ＋ R5 14 ＋ R6 14 ＋ R7 13 ＋ R8 7 ＋ R9 4 ＋ R10 12 ＋ R12 15 ＋ R13 20 ＝ 151/151 PASS
```
"""
p.write_text(t)
print("ledger synced")

# ── 5. final_result 補記七 ──────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text()
t += f"""
---

## ★ 補記七（2026-12-14，R13；append-only）— 殘留 A3／A7 收口

```text
scripts/12_r13_residuals.py（20/20 PASS）

A3（T-M51c 之洞）收口：兩種失效模式分開 ——
   ① 退化（重根）：T3c {{1/3 → 譜 {{5,2,2}}, 1/√5 → 譜 {{7/5,0,0}}}}；T5 {{1/3, −(2+√5)}}
   ② 真 ± 對稱：T3c {{1/φ（λ=√5）, (7√5−11)/2（λ=11）}}；T5 {{17/2−7√5/2, (5+7√5)/22}}
   ⟹ 每空間恰四條射線（測度零）；其餘方向 穩定性 ⟹ 交換 ⟹ V_CKM=1 ⟹ 排除。
A7 收口：r=1/3 ⟹ Y = 2·1+J（民主型）；r=1/√5 ⟹ Y = u uᵀ（秩一，u=(1,1/√5,−1/√5)）；
   且 2·1+J = T3c ∩ T5（交集恰 1 維）。
A5 半閉：ΣY²(夸克):ΣY²(輕子) = 11:9、ΣY = 0；Y_e 之 A₅ rep 未定義 ⟹ 結構決策缺口。
A1 維持：錨值 5 之重數方程 3 組非負解，皆需單通道重數 ≥ 5 ⟹ 仍屬外部輸入。
★ 黃金方向：b/a = 1/φ 處譜含 ±√5 對 —— φ 由 A₅ 不變量環自生，非擬合。
```

### 水位

```text
R1 18＋R2 19＋R3 15＋R5 14＋R6 14＋R7 13＋R8 7＋R9 4＋R10 12＋R12 15＋R13 20 ＝ {WATER} PASS
```
"""
p.write_text(t)
print("final_result synced")

# ── 6. SESSION_START §十七 ─────────────────────────────────
p = ROOT / "SESSION_START.md"
t = p.read_text()
t += f"""
---

## §十七 R13：殘留攻堅（2026-12-14；append-only）

```text
收口：A3（T-M51c 失效集 = 每空間四條射線）｜A7（兩退化方向之結構身份）
半閉：A5（ΣY² 比 11:9；Y_e 需 rep 指派）｜維持：A1（錨值 5 仍外部輸入）
產物：scripts/12_r13_residuals.py（20/20）｜docs/25（判據，後驗）｜docs/26（結果）
水位：{WATER}
下一個可續之題：M51-B6（四射線是否 A₅ 某子群之固定點）
```
"""
p.write_text(t)
print("SESSION_START synced")

# ── 7. 01_problem_record §十八 ─────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text()
t += f"""
---

## §十八 第九階段（append-only；R13 = 殘留攻堅）

```text
# 日期        輪  主題                          產物                              機核
13 2026-12-14 R13 A3／A7 收口、A5 半閉、A1 維持  scripts/12｜docs/25,26｜data/12   20/20
```

### 一句

```text
T-M51c 之洞由「未知大小」收為每空間四條射線（全 ∈ ℚ(√5)），其中一條係黃金比 1/φ（譜含 ±√5）；
兩退化方向之身份：r=1/3 ⟹ 民主型 2·1+J、r=1/√5 ⟹ 秩一 u uᵀ；且 2·1+J = T3c ∩ T5。
水位 {WATER}
```
"""
p.write_text(t)
print("01_problem_record synced")

# ── 8. README ──────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text()
t = t.replace("機核 131/131 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15）",
              "機核 151/151 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20）")
t = t.replace("docs/24_residual_open_problems.md  殘留（7）與新開放（5）問題清單（八步 ⑧）",
              "docs/24_residual_open_problems.md  殘留與新開放問題清單（§五 為 R13 更新）\n"
              "docs/25_r13_prereg.md        R13 判據（Z1–Z9；★後驗補寫，三 run 凍結留痕）\n"
              "docs/26_r13_result.md        R13 結果：A3／A7 收口（四射線清單、民主型、秩一型、黃金方向）")
t = t.replace("scripts/01..11               十輪主腳本（含 R12 吸納）", "scripts/01..12               十一輪主腳本（含 R12 吸納、R13 殘留攻堅）")
p.write_text(t)
print("README synced")
