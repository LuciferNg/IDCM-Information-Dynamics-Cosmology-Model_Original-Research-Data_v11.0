# docs/08 — 腳本清冊（manifest）＋ 產物對應

> 2026-11-30 ｜ 八步收尾 ①（腳本歸檔）之清冊。任何新增腳本／探針須在此 append「更新節」，禁改原計數行。

## §1 L1／L2／L3 正典（`scripts/[0-9][0-9]_*.py`，共 13 支）

| 腳本 | 功能 | 產物 data | 對應文檔節 | 檢查數 |
|:--|:--|:--|:--|--:|
| `00_reproduction_gate.py` | 重現閘（錨量＋譜恆等） | `data/00` | `docs/00 §〇`、`docs/01` | 25 |
| `01_route_transcription.py` | 路線抄實（逐字 regex 斷言） | `data/01` | `docs/01 §1–§3` | 21 |
| `02_route_A_operator_identity.py` | 路 A：`N_O38` 算子身份 | `data/02` | `docs/02 §2–§3` | 14 |
| `03_route_D_time_anchor.py` | 路 D：時間錨 sector 盲 | `data/03` | `docs/03 §1–§4` | 12 |
| `04_route_C_vacuum_bridge.py` | 路 C：真空接駁 | `data/04` | `docs/04 §1–§3` | 8 |
| `05_dof_purity_audit.py` | 逐路 dof／純度＋扇區定理 | `data/05` | `docs/05 §2` | 9 |
| `06_verdict_assembly.py` | 判詞裝配（總判） | `data/06` | `docs/05 §1` | 9 |
| `07_robustness_multiplier.py` | 乘子延伸（漏洞封堵） | `data/07` | `docs/02 §3.3` | 3 |
| `08_L2_independent_verifier.py` | L2 獨立重推（cos 式譜／正弦乘積／直加） | `data/08` | `docs/02 §3.1` | 15 |
| `09_L3_doc_crosscheck.py` | L3 docs↔data 數字追溯 | `data/09` | `docs/05 §0` | 43 |
| `10_cross_record_absorption.py` | 跨記錄吸收（M26 ZK1／M34） | `data/10` | `docs/06 §一–§四` | 16 |
| `11_defect_anchor_record.py` | `M₀` 定性（defect anchor） | `data/11` | `docs/07 §1–§6` | 6 |
| `12_defect_count_family.py` | FAM3 類數族整數障礙 | `data/12` | `docs/07 §5`（附註） | 4 |

## §2 共用／驅動

| 檔 | 角色 | 說明 |
|:--|:--|:--|
| `lib_spectrum.py` | 共用譜族構造器 | 被 02／03／04／07 import；不產出 data |
| `run_chain.sh` | driver（預設 dry-run） | 次序 00→05→07→08→06→09→10→11→12；`--run` 才執行 |

## §3 oneoff／探針（不入 L1 glob）

| 檔 | 來源 | 產物 | 定性 |
|:--|:--|:--|:--|
| `oneoff/probes_M30/m30_mera_probe.py` | scratch（本 session） | 只印 stdout | **doc-only**：176 新模 88 個、和 176；`n=1..44` even/odd = 46/44。判定見 `docs/06 §一`（以 `scripts/10` 為正典） |
| `oneoff/probes_M30/m26_zk1_probe.py` | scratch（本 session） | 只印 stdout | **doc-only**：`R`、`d_eff`、深度表 —— 正典已由 `scripts/10` 重建 |
| `oneoff/probes_M30/m30_defect_count_probe.py` | scratch（本 session） | 只印 stdout | **doc-only**：15 底 `log_b N` —— 正典已由 `scripts/12` 落盤 |

> 不補寫 JSON：三支探針之數字全由正典腳本（10／12）重算落盤，事後補寫屬回溯污染。

## §4 缺口誠實聲明

```
· 無 runtime 大檔（本記錄全部計算秒級）
· data 全為 JSON（12 份）；logs 12 份（canonical `NN.log`）＋ 鏈重跑記錄 `_chain_rerun*.txt`
· 審計器 `13_audit_verify.py` 於本節之後新增（見 §5 更新節）
```

## §5 更新節（append-only）

```
2026-11-30：新增 `13_audit_verify.py`（A1–A9 自寫審計器；產物 data/13，對應 docs/08 §1 之外，
            屬 meta 審計 ⟹ A3／A4 對 meta 排除）。前 §1 計數「13 支」已含 12，未含 13；
            本節生效值 = L1/L2/L3 共 14 支（含 13）。
```

## §6 更新節二（append-only）

```
2026-11-30（殘留攻堅）：新增 `14_residual_attack.py` —— R1 校準恆等式真空性｜R2 M6 帳本扇區分解｜
            R3 有量綱扇區 rank-1；產物 `data/14_residual_attack.json`；對應 `docs/09`；10/10 PASS。
            生效 L1/L2/L3 共 15 支（00–14）；data 15 份；logs 15 份 canon。
```

## §7 更新節三（append-only）

```
2026-11-30（v10 錨對齊）：新增 `15_v10_anchor_alignment.py` —— A1 恆等（R/l_P ≡ M_Pl/ħω）｜
            A2 命中重算（137^28.5 dev 0.057%）｜A3 唯一性＋誠實 p（4.9%）｜A4 指數結構｜A5 秩｜
            A6 v10 路徑 A/B 標籤；產物 `data/15_...json`；對應 `docs/10`；11/11 PASS；v10 零寫入。
            生效 L1/L2/L3 共 16 支（00–15）；data 16 份；logs 16 份 canon；docs 11 份。
```

## §8 更新節四（append-only）

```
2026-11-30（錨數硬化＋漂白掃描）：新增 `16_anchor_number_hardening.py` —— P1 三重判準（凍結 tol／
            底 137 條件 p／預註冊罰則階梯）｜P2 全 v11「零參數×M₀」並存句掃描（10 行、未標 3）；
            產物 `data/16_...json`；對應 `docs/11`；4/4 PASS。生效 L1/L2/L3 共 17 支（00–16）；
            data 17 份；logs 17 份 canon；docs 12 份。
```

## §9 更新節五（append-only）

```
2026-11-30（審計器 mutation test）：新增 `17_audit_mutation.py` —— 沙盒注入 10 項缺陷（含 control）
            驗證審計器會紅；產物 `data/17_audit_mutation.json`；對應 `docs/12`。
            同時 `13_audit_verify.py` 因修補盲點而增兩閘（A3b 集合完整性／A4b 合計行）。
            生效 L1/L2/L3 共 18 支（00–17）；data 18 份；logs 18 份 canon；docs 13 份。
```

## §10 更新節六（append-only）

```
2026-11-30（零參數閘）：新增 `18_zero_param_gate.py` —— G 判別器（a/f 兩軸，5 案自校）｜
            A 語料分類帳｜R rank-1 三條比值（ħc/a₀ : t : Λ）；產物 `data/18_...json`；
            對應 `docs/13`；10/10 PASS。生效 L1/L2/L3 共 19 支（00–18）；
            data 19 份；logs 19 份 canon；docs 14 份。
```

## §11 更新節七（append-only）

```
2026-11-30／12-03（跨記錄封口吸收）：新增 `19_cross_closure_absorption.py` —— M25 N6 答（通道=μ）｜
            M26 乘積譜承載 no-go（獨立重算 span/dex/N；K 差異 84.92 vs 98.77 已回執）｜M2 C17 同構；
            產物 `data/19_...json`；對應 `docs/14`；10/10 PASS。生效 L1/L2/L3 共 20 支（00–19）；
            data 20 份；logs 20 份 canon；docs 15 份。
```

## §12 更新節八（append-only）

```
2026-12-04（Handoff 賬目審計）：新增 `20_handoff_ledger_audit.py` —— H1–H10 十閘（完整性／斷鏈／重複／
            逆向／待承接／內容 vs 回執／ping-pong／自指／延遲／入向 note）；產物 `data/20_...json`；
            對應 `docs/15`；10/10 PASS。生效 L1/L2/L3 共 21 支（00–20）；data 21 份；logs 21 份；docs 16 份。
```

## §13 更新節九（append-only）

```
2026-12-04（缺陷局部化掃描）：新增 `21_defect_localization.py` —— N_O38 與 μ 各掃 5,600 候選
            （14 底 × 400 半整數）⟹ 兩者 <1e−3／<1e−4 皆 0 命中（強負）；並證 μ ≡ N_O38/N_IDCM；
            產物 `data/21_...json`；對應 `docs/16`；7/7 PASS。生效 L1/L2/L3 共 22 支（00–21）；
            data 22 份；logs 22 份；docs 17 份。
```

## §14 更新節十（append-only）

```
2026-12-04（ZK2 收口）：`14_residual_attack.py` 由 10 檢查增至 **11** —— R2.4 改為 append-only
            雙行並存檢查（≤9 原文 ∧ ≤10 附註），新增 R2.5（X/M₀ = 0.00256/0.027900915 = 0.091753263289，
            dev < 1e−6 對 M6 之 0.09175326329）。全景：L1–L3 22 支；檢查 258。
`docs/09` §R2 附註更正（≤9 → ≤10）；`docs/16` §7 四族全封（M8，標對方結果）。
```

## §15 更新節十一（append-only）

```
2026-12-04（密度地板一致性）：新增 `22_density_floor_check.py` —— 對 M8 之三點 E(tol) 做線性定理檢定
            （比值 2.9837／6.4737、α=0.643）、整數重數搜尋（m=(6,20,31) 0.545%）、不可跨 tol 比較之推論；
            產物 `data/22_...json`；對應 `docs/17`；6/6 PASS。生效 L1/L2/L3 共 23 支（00–22）；
            data 23 份；logs 23 份；docs 18 份；檢查 264。
```

## §16 更新節十二（append-only）

```
2026-12-04（新閘 mutation 覆蓋）：`17_audit_mutation.py` 注入集 8 → **16**（M9–M15 覆蓋 A8l–A8r）；
            `13_audit_verify.py` 增 A8r（docs/09 ↔ data/14 X/M₀ 與 ≤10）並強化 A8l／A8o／A8p；
            audit 35 → **36** 檢查。首跑 14/16，M13／M15 漏閘，修後 16/16。
            生效：L1 23 支；檢查 264；docs 18。
```

## §17 更新節十三（append-only）

```
2026-12-04（密度地板 v2）：新增 `23_density_floor_v2.py` —— 自算 P(0)=e^{−λ̂}（1e−6 → 0.857、
            1e−8 → 0.999）、驗 λ̂ ∝ tol（α = 1.0844）、驗 R 可達／N_O38 不可達（族上限 1e25）、
            檢查 docs/16 §8 與 docs/17 §7–§9 更正已落地；產物 `data/23_...json`；8/8 PASS。
            生效 L1/L2/L3 共 24 支（00–23）；data 24 份；logs 24 份；docs 18 份；檢查 272；audit 37。
```

## §18 更新節十四（append-only，2026-12-04 收尾）

```
① 核心推導文檔補閘：A8t／A8u／A8v（docs/02／03／04 ↔ data/02／03／04）；audit 37 → **40**
② mutation 注入集 16 → **19**（M16–M18），並 M9 改為動態讀 MUTS 總數 ⟹ 19/19 全抓
③ `21_defect_localization.py` 由 7 → **9** 檢查（B4.1 檢定力 2.59%；B4.2 精確形式決定性）
④ 生效：L1/L2/L3 共 24 支；data 24；logs 24；docs 18；檢查 **284**（275 ＋ 06 之 9）；audit **40**；合計 **324**
```

## §19 更新節十五（append-only，2026-12-04）

```
新增 `24_zk4_prereg.py`（8 checks）：ZK4 三條 M₀-無關比值之機核、恆等 r₁≡r₂·r₃、誤差預算、
      預註冊判死門檻；產物 `data/24_zk4_prereg.json`
新增 `25_doc_number_provenance.py`（3 checks）：全 corpus ≥6 位有效數字溯源（pool 708、
      token 213、未溯源 0）；★ 排除自身輸出以免自我污染；產物 `data/25_...json`
生效：L1/L2/L3 共 **26** 支（00–25）；data **26**；logs **26**；docs **20**；
      檢查 **297**（288＋06 之 9）
```

## §20 更新節十六（append-only，2026-12-04）

```
新增 `26_short_number_gate.py`（3 checks）：3–5 位有效數字之【近似命中】漂移偵測
      （精度自適應配對 → 帶 [3e−6,3e−3] 內者判「同量異版」）；產物 `data/26_...json`
      ⟹ 迫出 docs/10 §2 之解析 null 算術錯（E 0.0503 → 0.065688；P 4.90% → 6.358%；1/E → 15.22）
生效：L1/L2/L3 共 **27** 支（00–26）；data **27**；logs **27**；docs **21**；檢查 **302**；audit **44**；合計 **346**
```

## §21 更新節十七（append-only，2026-12-04）

```
新增 `27_a3_null_robustness.py`（6 checks）：A3 null 之零假設敏感度 —— 精確枚舉 5600 rung、
      三種 null（全跨度 4.52%／文檔式 4.90%／局部 6.90%）＋MC 2×10⁶（6.18%）
      ⟹ 137^{28.5} 之 p 誠實報法 = **4.5–6.9%**；產物 `data/27_a3_null_robustness.json`
生效：L1/L2/L3 共 **28** 支（00–27）；data **28**；logs **28**；docs **22**；檢查 **309**；audit **45**；合計 **354**
```

## §22 更新節十八（append-only，2026-12-15）

```
新增 `28_inbound_handoff_adjudication.py`（7 checks）：入向 handoff 裁定 ——
      register 全解析（6,360 events、入向 21）＋ 新入向逐條入檔 ＋ μ ≡ M₀/M_Pl 機核
      ＋ √(8π) 橋（M₀/M_Pl 約化）＋ dex 容量差（17.746208）＋ ħω_ring／N_O38 恆等
      ⟹ 裁定 M55 之 (a)【是】、(b)【是：須新算子類】；產物 `data/28_inbound_handoff_adjudication.json`
生效：L1/L2/L3 共 **29** 支（00–28）；data **29**；logs **29**；docs **23**；檢查 **316**；audit **46**；合計 **362**
```

## §23 更新節十九（append-only，2026-12-20）

```
新增 `29_m62_r4_verification.py`（7 checks）：入向回執輪 ——
      register 全解析（6,870 events、入向 27、新入向 6）＋ M62 閉式獨立重核
      （span = csc²(π/88) = 784.96466444239；coth²(γ/2) ≟ 4span² − 2，相對差 1.646e−13）
      ＋ dex 帳（6.391760；缺口 14.249298，16.9286 作廢）
      ＋ ★關係（6.3918 ≟ 2·2.8949 + log10 4，差 6.1e−8 ⟹ 非獨立量）＋ dof 軸不併入
      產物 `data/29_m62_r4_verification.json`
配套：docs/23（回執輪記錄）｜docs/22 §3（附註）｜audit A8ad｜mutation M26
      ｜scripts/20 H6d（「回執請求」≠ 回執）｜docs/15 §13
生效：L1/L2/L3 共 **30** 支（00–29）；data **30**；logs **30**；docs **24**
      檢查 **325**；audit **47**；合計 **372**；mutation **26/26**（27 PASS）
```

## §24 更新節二十（append-only，2026-12-21）

```
新增 `30_m1_anchor_proportion.py`（8 checks）：M1 錨比例請核 ——
      γ 恆等式精確化簡（γ₄ − γ₈ + γ₁₂ − γ₁₆ + γ₂₀ = 1；Σ(−1)^(k+1)cos(kπ/11) = 1/2）
      ＋ M1 兩 δ 重算與反推參考 M₀（1891 型分數）＋ 錨鏈判定（H₀ ∈ SCALE0 ⟹ n = 0）
      ＋ C8 κ ≡ H₀/ω_ring（M8 自更正所引係數，相對差 1.85e−13）
      產物 `data/30_m1_anchor_proportion.json`
配套：docs/24（M1 請核／M2 回執）｜audit A8ae｜mutation M27
生效：L1/L2/L3 共 **31** 支（00–30）；data **31**；logs **31**；docs **25**
      檢查 **334**；audit **48**；合計 **382**；mutation **27/27**（28 PASS）
```
