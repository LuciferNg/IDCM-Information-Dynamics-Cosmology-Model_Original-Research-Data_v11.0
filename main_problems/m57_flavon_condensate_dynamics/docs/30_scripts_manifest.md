# M57 腳本清冊（scripts manifest）

> 由現場狀態生成，以 `scripts/17_audit_verify.py` 之 L1/A1 段核對。

## §一 支 → 產物 → 文檔

| 腳本 | 輪 | 主題 | gates | data | log |
|:--|:--|:--|:--:|:--|:--|
| `01_r1_mu2_spectral.py` | R1 | Q1 存在性：5-plet 可否凝聚 | 33/33 | `01_r1_mu2_spectral.json` | `01_r1_mu2_spectral.txt` |
| `02_r2_orbits.py` | R2 | Q3 殘餘對稱 | 26/27 | `02_r2_orbits.json` | `02_r2_orbits.txt` |
| `03_r3_timing.py` | R3 | Q2 凝聚時序 | 12/12 | `03_r3_timing.json` | `03_r3_timing.txt` |
| `04_r4_multiplicity_isotropy.py` | R4 | Z1 重數讀法；Z4 凝聚幅度 | 11/11 | `04_r4_multiplicity_isotropy.json` | `04_r4_multiplicity_isotropy.txt` |
| `05_r5_cubic.py` | R5 | Z2 含三次之完整位能；Z3 無熱浴分支 | 6/6 | `05_r5_cubic.json` | `05_r5_cubic.txt` |
| `06_r6_joint.py` | R6 | 殘留 R1（多扇區聯立）＋R2（m／前提）＋R3（三次值） | 14/14 | `06_r6_joint.json` | `06_r6_joint.txt` |
| `07_r7_obs_selector.py` | R7 | 殘餘型之觀測裁決 | 7/7 | `07_r7_obs_selector.json` | `07_r7_obs_selector.txt` |
| `08_r8_icosahedron.py` | R8 | mode→irrep 路由（H-face）＋ 各扇區 μ² | 14/15 | `08_r8_icosahedron.json` | `08_r8_icosahedron.txt` |
| `09_r9_correction.py` | R9 | 自查更正 R7 ＋ 3 維 irrep 機具（R5） | 14/15 | `09_r9_correction.json` | `09_r9_correction.txt` |
| `10_r10_rho3.py` | R10 | R5：ρ₃ 顯式 ＋ M50 R40 A0/A1/A4 獨立重算 | 13/15 | `10_r10_rho3.json` | `10_r10_rho3.txt` |
| `11_r11_crossrep.py` | R11 | R5 餘：cross-rep (3⊗3') 顯式；(4⊗5) 只維數 | 13/14 | `11_r11_crossrep.json` | `11_r11_crossrep.txt` |
| `12_r12_convention.py` | R12 | 解析上界 vs 機核對撞 | 5/6 | `12_r12_convention.json` | `12_r12_convention.txt` |
| `13_r13_pushforward.py` | R13 | pushforward（兩側）之裁決計算 | 7/7 | `13_r13_pushforward.json` | `13_r13_pushforward.txt` |
| `14_r14_crossrep_pf.py` | R14 | cross-rep (3,3') pushforward 重算 | 6/7 | `14_r14_crossrep_pf.json` | `14_r14_crossrep_pf.txt` |
| `15_r15_residuals.py` | R15 | R1–R6 一次攻（可算者） | 10/10 | `15_r15_residuals.json` | `15_r15_residuals.txt` |
| `16_r16_r2_complete.py` | R16 | R2 完整枚舉（8 子群 + 正則） | 3/6 | `16_r16_r2_complete.json` | `16_r16_r2_complete.txt` |
| `18_r18_axis_compare.py` | R18 | fix(R5) vs fix(R5ᵀ) 對照 | 4/5 | `18_r18_axis_compare.json` | `18_r18_axis_compare.txt` |
| `19_r19_a1_c4_quartic.py` | R19 | A1 (4,5) 通道｜C4 兩軸度規｜quartic 幅度 | 8/8 | `19_r19_a1_c4_quartic.json` | `19_r19_a1_c4_quartic.txt` |
| `20_r20_ak1_basis_free.py` | R20 | AK1 basis-free 秩 ＋ M50 矩陣對照（交纏子 S） | 8/8 | `20_r20_ak1_basis_free.json` | `20_r20_ak1_basis_free.txt` |

## §二 文檔索引（docs/）

· 01_r1_prereg.md｜02_r1_result.md｜03_r2_prereg.md｜04_r2_result.md｜05_r3_prereg.md｜06_r3_result.md｜07_r4_prereg.md｜08_r4_result.md｜09_r5_prereg.md｜10_r5_result.md｜11_r6_prereg.md｜12_r6_result.md｜13_r7_prereg.md｜14_r7_result.md｜15_r8_prereg.md｜16_r8_result.md｜17_r9_prereg.md｜18_r9_result.md｜19_r10_prereg.md｜20_r10_result.md｜21_r11_prereg.md｜22_r11_result.md｜23_r12_prereg.md｜26_r13_result.md｜27_r14_result.md｜28_r15_result.md｜29_r16_result.md｜30_scripts_manifest.md｜31_r18_result.md｜32_r19_prereg.md｜33_r19_result.md｜34_inbound_r59_processing.md｜35_r20_prereg.md｜36_r20_result.md

## §三 缺口感明

```text
① docs 24／25 缺：R12 之結果併入 docs/26。
② R14／R18 無預註冊（承接 R13 B1、回應 M50 R58）；R19、R20 有預註冊。
③ docs/11（R6）為事後謄寫，已標明。
④ 無 oneoff／probes；探針已升為正典支 12–16、18–20。
⑤ 全部 data < 20 KB。
⑥ 審計器 17 不入 L1 水位。
⑦ docs/34 為入站處理（無腳本無 data）。
```
