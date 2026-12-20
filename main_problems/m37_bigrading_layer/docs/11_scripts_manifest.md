# M37 docs/11 — 腳本清冊（scripts manifest）＋ 產物／文檔對照

**用途**: 八步①（腳本歸檔）之清冊。逐支列「產物 data」「stdout log」「對應文檔節」。
**核對方式**: `scripts/NN_x.py` ⟷ `data/NN_*.json` ⟷ `logs/NN.txt`（stem 一致）；由 `scripts/11` 之 F1 覆蓋。

---

## §1 正典支（12 支，全部在 `scripts/`，無 oneoff／probes 目錄）

| # | 腳本 | 輪次 | 產物 data | log | 對應文檔 |
|:--|:--|:--|:--|:--|:--|
| 00 | `00_reproduction_gate.py` | R1 重現閘 | `00_reproduction_gate.json` | `logs/00.txt` | docs/01 |
| 01 | `01_h3_z2xz2.py` | R2 H3 | `01_h3_z2xz2.json` | `logs/01.txt` | docs/02 |
| 02 | `02_h2_threshold.py` | R3 H2 | `02_h2_threshold.json` | `logs/02.txt` | docs/03 |
| 03 | `03_h1_z4_chain.py` | R4 H1 | `03_h1_z4_chain.json` | `logs/03.txt` | docs/04 |
| 04 | `04_nogo_theorem.py` | R5 一般定理 | `04_nogo_theorem.json` | `logs/04.txt` | docs/05 |
| 05 | `05_audit_doc_numbers.py` | R1–R5 交付審計 | `05_audit.json` | `logs/05.txt` | docs/01–05 §水位（另 docs/05 §9 記全鏈） |
| 06 | `06_category_closure.py` | R6 範疇封閉 | `06_category_closure.json` | `logs/06.txt` | docs/07 |
| 07 | `07_audit_r6.py` | R6 交付審計 | `07_audit_r6.json` | `logs/07.txt` | docs/07 §9 |
| 08 | `08_which_line.py` | R7 兩線判別 | `08_which_line.json` | `logs/08.txt` | docs/08 |
| 09 | `09_audit_r7.py` | R7 交付審計 | `09_audit_r7.json` | `logs/09.txt` | docs/08 §6 |
| 10 | `10_r8_isotypic.py` | R8 M39 核實＋𝒪′ 重掃 | `10_r8_isotypic.json` | `logs/10.txt` | docs/10 |
| 11 | `11_audit_r8.py` | R8 交付審計＋收尾全鏈 | `11_audit_r8.json` | `logs/11.txt` | docs/10 §8 |

## §2 水位（每支自跑、自寫 json；log 由收尾統一重定向）

```
00: 41 ｜01: 33 ｜02: 12 ｜03: 7 ｜04: 19 ｜05: 27 ｜06: 12 ｜07: 20 ｜08: 12 ｜09: 19 ｜10: 10 ｜11: 22
合計 = **234 / 234 PASS，0 FAIL**（由 scripts/11 F1／F4 核，data/11_audit_r8.json）
```

## §3 缺口與誠實聲明

```
· 本記錄 scripts/ 內**無** oneoff／probes 目錄：所有探針（含 heredoc 修補）皆已升為上述正典支，
  逐條對照：scripts/00 之 ℚ(√5) 算術（首輪 NaN/共軛錯）→ 已內嵌；scripts/01 之 Sym 上限修補 → 已內嵌；
  scripts/02 之 w=2 剖面期望值更正 → 已內嵌；scripts/04 之 N6／N8 恆真閘改真閘 → 已內嵌；
  scripts/08 之 A/B 配置與密度族 → 本支；scripts/10 之 POW 表 → 由類階公式生成（非硬編碼）
· 審計支（05／07／09／11）無獨立 docs：其判詞以「水位行」形式落在被審計之 doc 與本清冊 §2；
  這是刻意設計（避免審計器自寫文檔造成回聲污染）
· runtime 大檔：本記錄**無**（全部 data 為 < 100 KB JSON）
· 無 .npy／.fits／外部下載
```

---

## §4 更新節（2026-12-16 收尾；append-only，§1 之 12 支／§2 之 234 為當時水位，原文保留）

**本節補列 R9–R15 之 7 支（12–18）＋收尾審計支（19）**：

| # | 腳本 | 輪次 | 產物 data | log | 對應文檔 |
|:--|:--|:--|:--|:--|:--|
| 12 | `12_r9_odd_sector.py` | R9 M40 奇支 | `12_r9_odd_sector.json` | `logs/12.txt` | docs/13 |
| 13 | `13_r10_reflection_z2.py` | R10 N5（反射 ℤ₂） | `13_r10_reflection_z2.json` | `logs/13.txt` | docs/14 |
| 14 | `14_r11_mirror_orientation.py` | R11 N7（mirror） | `14_r11_mirror_orientation.json` | `logs/14.txt` | docs/15 |
| 15 | `15_r12_sigma_decision.py` | R12 假設 σ=+1 | `15_r12_sigma_decision.json` | `logs/15.txt` | docs/16 |
| 16 | `16_r13_hodge_diamond.py` | R13 N10（菱陣） | `16_r13_hodge_diamond.json` | `logs/16.txt` | docs/17 |
| 17 | `17_r14_modn.py` | R14 R5（ℤ/n） | `17_r14_modn.json` | `logs/17.txt` | docs/18 |
| 18 | `18_r15_v10_internal.py` | R15 N4／N9（v10 內推） | `18_r15_v10_internal.json` | `logs/18.txt` | docs/19 |
| 19 | `19_audit_closeout.py` | 收尾審計 R9–R15 | `19_audit_closeout.json` | `logs/19.txt` | 本清冊 §5 |

**§1 之計數更正**：正典支由 12 → **20**（00–19）。**§2 之水位更正**：234 → **293**（00–18），
加收尾審計支後 grand = **307**（= 293 + 14；由 `scripts/19` 之 J2／J11 現算，非手填）
（原稿誤書 313 —— 係把 19 支腳本數當成 19 條閘之誤；`scripts/19` 實為 14 條 ⟹ 307）。

**stem 對齊更正**：`data/05_audit.json` → `data/05_audit_doc_numbers.json`（script basename 為 `05_audit_doc_numbers`；
scripts/05、07、09、11 之引用同步改；內容位元不變，n_pass = 27）。

## §5 收尾審計支（19）之判準

```
J1  data 00–18 全解析、n_fail = 0          J8  docs/18 ↔ data/17（ℤ/5 之 t=4）
J2  baseline 現算 == docs/19 所引 293       J9  docs/19 ↔ data/18（(70,64)、σ·sign(J) = −1）
J3  scripts／data stem 對齊                J10 清冊覆蓋 12–18
J4  logs/NN.txt 含 [PASS]                  J11 四件套總數一致
J5  docs/15 ↔ data/14（χ = ∓124）          J12 final_result §R15／problem_record §19
J6  docs/16 ↔ data/15（|χ|/2 = 62）        J13 無 oneoff／probes 缺口
J7  docs/17 ↔ data/16（29／65 物件）
```

