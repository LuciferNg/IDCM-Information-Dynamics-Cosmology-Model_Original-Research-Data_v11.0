# M51 腳本清冊（① 腳本歸檔）—— 全 50 支 ＋ 探針 8 支

> 本檔為 八步 ① 之正式清冊。重建於 2026-12-19（R32 收尾）。
> 計數方法：動態 glob `scripts/[0-9][0-9]_*.py`，非手打。

---

## §一 分組

| 組 | 範圍 | 支數 | 產物 | 說明 |
|:--|:--|--:|:--|:--|
| 正典（L1） | `01`–`37`（跳 `10`、`30`） | 35 | `data/<stem>.json` ＋ `logs/<stem>.txt` | 每支自寫 json；log 由 shell 重定向 |
| 審計器 | `10_audit_verify` | 1 | `data/10…json` ＋ `logs/10…txt` | 不計入水位（排除自己） |
| 收尾／同步工具 | `66`–`99` | 26 | 無（一次性改文檔／校驗） | 不入 L1 glob；逐一列於 §三 |
| 探針（探索性） | `scripts/oneoff/probes_m51/` | 8 | 無（只印 stdout，數值落 docs） | 不入 L1 glob |

合計 `scripts/*.py` ＝ **62** 支（35 ＋ 1 ＋ 26）。

---

## §二 正典逐支對位（script ↔ data ↔ log ↔ 文檔）

| 支 | 輪次 | data | log | 文檔節 |
|:--|:--|:-:|:-:|:--|
| `01_r1_q0_count` | R1 | ✓ | ✓ | docs/01–02 |
| `02_r2_q1_structure` | R2 | ✓ | ✓ | docs/03–04 |
| `03_r3_q2q3_fixedpoint` | R3 | ✓ | ✓ | docs/05–06 |
| `04_r5_mt3_stability` | R5 | ✓ | ✓ | docs/09–10 |
| `05_r6_mt1_census` | R6 | ✓ | ✓ | docs/11–12 |
| `06_r7_f7_poles` | R7 | ✓ | ✓ | docs/13–14 |
| `07_r8_ward_check` | R8 | ✓ | ✓ | docs/15–16 |
| `08_r9_fish_numeric` | R9 | ✓ | ✓ | docs/17–18 |
| `09_r10_routeA_consequence` | R10 | ✓ | ✓ | docs/19–20 |
| `11_r12_m52_absorption` | R12 | ✓ | ✓ | docs/22–23 |
| `12_r13_residuals` | R13 | ✓ | ✓ | docs/25–26 |
| `13_r14_assembly` | R14 | ✓ | ✓ | docs/27–28 |
| `14_r15_pi_audit` | R15 | ✓ | ✓ | docs/29–30 |
| `15_r16_mass_ratio_curve` | R16 | ✓ | ✓ | docs/31–32 |
| `16_r17_ratio_relation` | R17 | ✓ | ✓ | docs/33–34 |
| `17_r18_beta_closure` | R18 | ✓ | ✓ | docs/35–36 |
| `18_r19_colour_assignment` | R19 | ✓ | ✓ | docs/37–38 |
| `19_r20_multiflavour` | R20 | ✓ | ✓ | docs/39–40 |
| `20_r21_kappa_moot` | R21 | ✓ | ✓ | docs/41–42 |
| `21_r22_ray_group` | R22 | ✓ | ✓ | docs/43–44 |
| `22_r23_two_loop_census` | R23 | ✓ | ✓ | docs/45–46 |
| `23_r24_masters` | R24 | ✓ | ✓ | docs/47–48 |
| `24_r26_master_numeric` | R26 | ✓ | ✓ | docs/50–51 |
| `25_r27_assembly_algebra` | R27 | ✓ | ✓ | docs/52–53 |
| `26_r28_one_loop_recheck` | R28 | ✓ | ✓ | docs/54–55 |
| `27_r30_correction_audit` | R30 | ✓ | ✓ | docs/57–58 |
| `28_r31_laurent_correction` | R31 | ✓ | ✓ | docs/59–60 |
| `29_number_provenance_scan` | R32 | ✓ | ✓ | 本檔 §五 |
| `31_r33_sm_limit` | R33 | ✓ | ✓ | docs/63–64 |
| `32_r34_colour_bookkeeping` | R34 | ✓ | ✓ | docs/65–66 |
| `33_r35_propagation` | R35 | ✓ | ✓ | docs/67–68 |
| `34_r36_two_loop_anchor` | R36 | ✓ | ✓ | docs/69–70 |
| `35_r37_two_loop_engine` | R37 | ✓ | ✓ | docs/71–72 |
| `36_r38_sunset_params` | R38 | ✓ | ✓ | docs/73–74 |
| `37_r39_corner_audit` | R39 | ✓ | ✓ | docs/75–76 |

（R25＝`docs/49`、R29＝`docs/56` 為 register／handoff 輪，無獨立推導腳本。）

---

## §三 收尾／同步工具（26 支；一次性，無 data／log）

```text
66_r32_docs         R32 四件套／台帳／殘留節（append-only；水位現算）
67_r32_sync_b       四件套水位現算同步、README 重跑塊（R32）
68_r32_drift_fix    docs/42 之 2.98e13 → 2.98e4 更正 ＋20/29 之 provenance 補丁（R32）
69_r32_audit_upgrade 審計器升級：E1→AST、B2→現算、D2 去 116、加 A1f–A1i（R32）
70_r31_sync          R31 收尾同步
74_r28_sync 76_r27_sync 78_r26_sync 80_r24_sync 81_r23_sync 84_r20_sync 85_r19_sync
86_r18_sync 87_r17_sync 88_r16_sync 89_r15_sync 90_r14_sync 91_r13_sync
92_r12_doc_corrections  93_closeout_sync_r11  94_fix_stem_alignment  95_r8_sync
96_r7_sync  97_r5r6_sync  98_selfcheck  99_closeout_sync
```

---

## §四 探針（8 支 → `scripts/oneoff/probes_m51/`；只印 stdout ＝ doc-only）

| 探針 | 輪 | 用途 | 結論去向 |
|:--|:--|:--|:--|
| `m51_probe_sunset.py` | R26 | mpmath tanh-sinh 二維 sunset | 超時 180s（否決路線） |
| `m51_probe_sunset2.py` | R26 | Gauss–Legendre N=800 | ratio 差 4–7 量級 ⟹ 疑封閉式 |
| `m51_probe_di.py` | R26 | sigmoid 化 D=3.9 | ratio 7.28 |
| `m51_probe_di2.py` | R26 | 扇形分解 | NaN（路線死） |
| `m51_probe_di3.py` | R26 | Monte-Carlo | 7.28／2.14／1.20 |
| `m51_probe_di4.py` | R26 | 逐步定位 | ★ 定位到 `zxy` 漏一個 s |
| `m51_probe_laurent.py` | R31 | ε 窗口過大之擬合 | 常數誤差 1e−2，判不了 |
| `m51_probe_laurent2.py` | R31 | Richardson 逐階 | c0 退化為 0（方法死） |

★ 探針 → 正典支 對照：R26 之六支探針 ⟹ `scripts/24_r26_master_numeric.py`；R31 之兩支 ⟹ `scripts/28_r31_laurent_correction.py`。
本記錄**無** `oneoff` 以外之探針遺留（舊 ckpt 目錄未見 M51 產物）。

---

## §五 缺口誠實聲明

```text
① R28 之前「28_r31」之 run2 腳本已被 run3 覆寫（同一檔名），僅 run2 之日誌留存
   （logs/28_r31_laurent_correction.run2_FROZEN.txt）—— 屬 append-only 可接受損失，
   已在此登記；run1／run3 之腳本凍結副本俱在。
② 無 runtime 大檔（本記錄全為符號／小矩陣運算）；無 .npy／.fits。
③ 探針 8 支為 doc-only（只印 stdout）；依紀律【不追補 json】（事後補寫屬回溯污染）。
④ 28 支正典全部自寫 data json；log 一律由 shell 重定向（執行史見 README §重跑）。
```
