# M66 — 膨脹理論（時間膨脹閘｜加速之翻譯層｜大爆炸／暴脹之結構地位）

**狀態**：🟡 partial（R1–R3＝16/16 PASS）｜立題 2026-12-29｜推送同日

```text
T1 🟢 b ≡ dlnΔt/dln(1+z) = 1 導出（條件 P1 4:1 自相似 ＋ P2 c_ℓ=c；皆 v10 closed）
   → 與 DES b=1.003±0.011 一致 0.27σ；疲勞光 b=0 排除 91.18σ
T2 🟡 D_A ≡ comoving D_M ⟹ D_L=(1+z)D_M 與 ΛCDM 同式；「Etherington 失效」= 口徑 artifact
T3 🟡 加速 = 翻譯層：q_eff(0) = −0.289（ΛCDM −0.525，Δ 0.236）｜z_trans 0.566 vs 0.628
T4 🟡 大爆炸奇點／ℓ 上界未判（暴脹：M35 已判 W-field 不能作 inflaton）
```

## 一句話

```text
IDCM 無膨脹（1+z = 4^ℓ）。「疲勞光被否證」對 IDCM 有無效力？「加速」在 IDCM 有無實體？
「大爆炸／暴脹」在 v11 有無結構地位？—— 四問（T1–T4）
```

## 缺口出處（原句級）

```text
v11 M52 docs/35_v11_dynamics_gap_inventory.md:29-30（G9 w(z) 演化／G10 熱歷史 → 「待編排（M56 帳）」）
v11 M35 scripts/09_inflation_check.py:53（W-field 不能提供暴脹；接受 = 新部門 ＋ 新真空能）
v10 p10 docs/09:35（H3 宇宙不膨脹）；v10 O76 final_result.md:21（時間膨脹「同 ΛCDM，機制唔同」）
```

## 結構

```text
01_problem_record.md   §一 問題｜§二 出處｜§三 已知 K1–K12｜§四 T1–T4｜§五 K｜§六 Z
                       §七 格式｜§八 依賴｜§九 成本｜§十 輪次（append-only）
SESSION_START.md       開跑第一步（R1 已完成）＋硬界線
docs/01_r1_prereg.md   R1 預註冊（跑前凍結）
docs/02_r1_result.md   R1 結果（7/7 PASS）＋殘留 AA1–AA4
docs/03_r2_prereg.md   R2 預註冊｜docs/04_r2_result.md  D_A 慣例裁決（4/4；首跑 3/4 保留）
docs/05_r3_prereg.md   R3 預註冊｜docs/06_r3_result.md  加速翻譯層（5/5；首跑 4/5 保留）
scripts/01_r1_time_dilation.py → data/ ＋ logs/（同名對齊）
scripts/02_r2_convention.py    → data/ ＋ logs/（首跑 firstrun 另存）
scripts/03_r3_accel_translation.py → data/ ＋ logs/（首跑 firstrun 另存）
final_result.md        判詞表／公式／殘留 AA3–AA7／條件邊界
```

## 依賴（只讀）

```text
v10：O76（z 翻譯／D_A／D_L／時間膨脹）｜O213（L7 細化流、c 不動點）｜O132（z-不變）｜O140（FSR）
     O117（D_H 之 1/(1+z)）｜O91（O76 限定）｜O121（T_ring）｜O39／O73（41/60）｜O243｜O168
v11：M3／M6（41/60 鎖、錨與投影）｜M35（暴脹 no-go）｜M43（background）｜M52 docs/35（缺口帳）
     M57（T_c）｜M58（缺陷界）
```
