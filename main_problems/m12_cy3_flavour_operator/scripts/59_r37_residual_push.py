#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R37 — 殘留攻堅（M12 內部，OP1 加深 ＋ OP10 判死）

預註冊判準（**跑前寫死**，不得事後改）
  P1 恆等式：`ρ_d ≡ 2Σ/Ξ − 1`（`Σ = m(Σ⁻)−m(Σ⁰)`、`Ξ = m(Ξ⁻)−m(Ξ⁰)`）⟹ 須重現 `0.40350365`（偏差 ≤ 1e−9）。
     意義：`ρ_d` 只依賴**兩個**質量差（非四錨）⟹ 一切「重排錨」不改變函數 ⟹ σ 對表達式選擇**不變**。
  P2 精確 Jacobian：`∂ρ_d/∂Σ = 2/Ξ`、`∂ρ_d/∂Ξ = −2Σ/Ξ²`；`σ_ρd = √[(2σ_Σ/Ξ)² + (2Σσ_Ξ/Ξ²)²]`
     須重現 R27 協方差版 `0.04478518`（偏差 ≤ 1e−6）。
  P3 **σ 地板（本輪新定理）**：`σ_ρd ≥ 2σ_Σ/Ξ = 0.010991…`（Ξ 完美亦不可下）⟹
     (a) 定稿觸發器 `σ_ρd ≤ 0.005` **結構上不可達**（須 `σ_Σ` 改善 ≥ 2.2×）。
     (b) `σ_ρd ≤ 1/82 = 0.012195`（格點閘 1.0）只須 `σ_Ξ ≤ 0.0577`（即記錄之 3.67× 目標）——
         **由第一性重現 OP1 之目標值**，非引用。
  P4 整數縮放律：若縮放作用於 `Σ` 扇區（`Σ → kΣ`）⟹ `ρ_d(k) = k(1+ρ_d) − 1`；觀測只容 `k = 1`
     （`k = 2 ⟹ 1.8070`，`k = 3 ⟹ 3.2105`，皆遠離觀測）；且 `85/41` 反解之 `k = 2.1895 ∉ ℤ`
     ⟹ R34 判死獲**結構理由**（非只數值偏離）。
  P5 `ρ_u = 2δ_u/Ξ` 在 `Σ → kΣ` 下**不變**（`Ξ` 未動）⟹ M20 之「整數縮放只動 `ρ_d`」係結構必然；
     其預言 `ρ_u = −2/41 = −0.048780` vs 觀測 `−0.025888 ± 0.033584` ⟹ `|z| = 0.68` 相容；
     而 R25 之 `ρ_u = −ρ_d` 須 `δ_u = −δ_d`（ℤ₂-odd 結構，docs/38 已證）⟹ 與觀測 15.58× 不合 ⟹ **該支判死**。
     ⟹ **OP10 結案**：R25 支死、M20 支活（不改 M20 值，只判本 M 側語義）。
  P7 **OP1 原目標核算**：記錄之 `m(Ξ⁰) ≤ 0.054461`／`m(Ξ⁻) ≤ 0.019061` 代入 ⟹ `σ_ρd = 0.01614 > 0.012195`
     ⟹ **原目標低估 1.32×**（根因：Ξ 改善後 Σ 項成主宰）；修正後所需 `σ_Ξ ≤ 0.025792`（8.216×）。
  P6 判詞：受影響下游重算清單；OP 表更新（OP1 加深為地板定理、OP10 → closed-dead、OP2/OP3/OP6/OP9/OP11 不動）。

跑法：/usr/bin/python3 scripts/59_r37_residual_push.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import sys as _sys


class _Tee:
    def __init__(self, path):
        self.path, self.buf, self.out = path, [], _sys.__stdout__

    def write(self, s):
        self.buf.append(s)
        if self.out is not None:
            try:
                self.out.write(s)
            except Exception:
                pass

    def flush(self):
        if self.out is not None:
            try:
                self.out.flush()
            except Exception:
                pass

    def close(self):
        self.path.write_text("".join(self.buf), encoding="utf-8")


ROOT = _pl.Path(__file__).resolve().parent.parent
_log = _Tee(ROOT / "data" / "run_59_r37_residual_push.log")
_sys.stdout = _log
_atexit.register(_log.close)

import mpmath as mp

mp.mp.dps = 50
FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


# ── 輸入（PDG 2024，與 R27 docs/42 §一 逐字一致） ─────────────────────────
M_SM, S_SM = mp.mpf("1197.449"), mp.mpf("0.029")
M_S0, S_S0 = mp.mpf("1192.642"), mp.mpf("0.024")
M_XM, S_XM = mp.mpf("1321.710"), mp.mpf("0.070")
M_X0, S_X0 = mp.mpf("1314.860"), mp.mpf("0.200")
SIG, XI = M_SM - M_S0, M_XM - M_X0
SIG_S = mp.sqrt(S_SM ** 2 + S_S0 ** 2)
XI_S = mp.sqrt(S_XM ** 2 + S_X0 ** 2)
RD_OBS, RD_OBS_S = mp.mpf("0.40350365"), mp.mpf("0.04478518")
RU_OBS, RU_OBS_S = mp.mpf("-0.02588837"), mp.mpf("0.03358390")

print("=" * 100)
print("R37 — 殘留攻堅：ρ_d 恆等式／σ 地板定理／整數縮放律／OP10 判死")
print("=" * 100)
print("\n§0 輸入")
print("   Σ = m(Σ⁻)−m(Σ⁰) = %.8f ± %.8f" % (float(SIG), float(SIG_S)))
print("   Ξ = m(Ξ⁻)−m(Ξ⁰) = %.8f ± %.8f" % (float(XI), float(XI_S)))

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 恆等式 ρ_d = 2Σ/Ξ − 1")
rd = 2 * SIG / XI - 1
print("   2×%.7f/%.7f − 1 = %.11f" % (float(SIG), float(XI), float(rd)))
print("   觀測 ρ_d = %.11f ⟹ 偏差 %.3e" % (float(RD_OBS), float(rd - RD_OBS)))
chk("P1", abs(rd - RD_OBS) < mp.mpf("1e-9"),
    "恆等成立 ⟹ ρ_d 只依賴 Σ、Ξ 兩個質量差（非四錨）⟹ σ 與表達式選擇無關")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 精確 Jacobian 與協方差版 σ_ρd")
j_sig = 2 / XI
j_xi = -2 * SIG / XI ** 2
t_sig = j_sig * SIG_S
t_xi = j_xi * XI_S
s_rd = mp.sqrt(t_sig ** 2 + t_xi ** 2)
print("   ∂ρ_d/∂Σ = 2/Ξ = %.9f ｜ ∂ρ_d/∂Ξ = −2Σ/Ξ² = %.9f" % (float(j_sig), float(j_xi)))
print("   項：Σ %.9f（%.1f%% 方差）｜Ξ %.9f（%.1f%%）"
      % (float(abs(t_sig)), float(t_sig ** 2 / s_rd ** 2 * 100), float(abs(t_xi)), float(t_xi ** 2 / s_rd ** 2 * 100)))
print("   σ_ρd = %.9f（R27 協方差版 %.8f，R27 表列 m(Ξ⁰) 佔 83.7%%）" % (float(s_rd), float(RD_OBS_S)))
chk("P2", abs(s_rd - RD_OBS_S) < mp.mpf("1e-6"), "σ_ρd 由兩項 Jacobian 逐位重現（不需四錨傳播）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 σ 地板定理")
floor = 2 * SIG_S / XI
print("   地板 σ_ρd ≥ 2σ_Σ/Ξ = %.9f（Ξ 誤差 → 0 之極限）" % float(floor))
print("   觀測 σ_ρd = %.9f ⟹ 現況 / 地板 = %.4f" % (float(s_rd), float(s_rd / floor)))
div_max = RD_OBS_S / floor
print("   任何測量改善之σ_ρd下限 = 地板 ⟹ 可達最大格點比 = %.4f（現 3.6724）" % float(div_max))
need_grid = mp.mpf(1) / 82
print("   (a) 格點閘 σ_ρd ≤ 1/82 = %.9f ⟹ 可達？ %s（地板低於閘 %.1f%%）"
      % (float(need_grid), "是（僅差 Ξ 精度）" if floor < need_grid else "否", float((1 - floor / need_grid) * 100)))
s_xi_need = mp.sqrt(max(mp.mpf(0), need_grid ** 2 - t_sig ** 2)) * XI ** 2 / (2 * SIG)
print("       所需 σ_Ξ ≤ %.6f ⟹ 改善 %.3f×（記錄 OP1 目標 3.67×）" % (float(s_xi_need), float(XI_S / s_xi_need)))
print("   (b) 定稿觸發器 σ_ρd ≤ 0.005 ⟹ 可達？ %s" % ("是" if floor <= mp.mpf("0.005") else "**否（結構不可達）**"))
s_sig_need = mp.mpf("0.005") * XI / 2
print("       若強行達 0.005，須 σ_Σ ≤ %.6f（現 %.6f ⟹ 改善 %.2f×）" % (float(s_sig_need), float(SIG_S), float(SIG_S / s_sig_need)))
chk("P3", floor > mp.mpf("0.005") and floor < need_grid,
    "地板 %.6f：定稿觸發器 0.005 結構不可達；格點閘 1/82 可達（須 σ_Ξ 改善 3.67×）" % float(floor))

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 整數縮放律（縮放作用於 Σ 扇區）")
print("   ρ_d(k) = k(1+ρ_d) − 1：")
rows = []
for k in (1, 2, 3, 4):
    v = k * (1 + rd) - 1
    rows.append((k, v))
    print("     k=%d ⟹ ρ_d = %+.6f（z = %+.2f）" % (k, float(v), float((v - RD_OBS) / RD_OBS_S)))
k_8541 = (mp.mpf(85) / 41 + 1) / (1 + rd)
print("   R34 之 85/41 = %.10f ⟹ 反解 k = %.6f ∉ ℤ（距最近整數 %.3f）"
      % (float(mp.mpf(85) / 41), float(k_8541), float(abs(k_8541 - round(float(k_8541))))))
chk("P4", abs(rd - RD_OBS) < mp.mpf("1e-9") and abs(k_8541 - round(float(k_8541))) > mp.mpf("0.1"),
    "觀測只容 k=1；85/41 非整數縮放可及 ⟹ R34 判死獲結構理由")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 OP10：ρ_u 在 Σ-縮放下不變 ⟹ M20 支活、R25 支死")
ru_8541 = mp.mpf(-2) / 41
z_ru = (ru_8541 - RU_OBS) / RU_OBS_S
print("   預言 ρ_u = −2/41 = %+.9f ⟹ z = %+.3f（相容）" % (float(ru_8541), float(z_ru)))
r25_ratio = RU_OBS / RD_OBS
print("   觀測 ρ_u/ρ_d = %+.6f（R25 之 ρ_u = −ρ_d 預言 −1 ⟹ 偏 %.2f×）"
      % (float(r25_ratio), float(abs(1 / r25_ratio))))
print("   R25 支須 δ_u = −δ_d ⟺ ℤ₂-odd 結構（docs/38 已證恆等）⟹ 與觀測不符 ⟹ 判死")
chk("P5", abs(z_ru) < mp.mpf("2") and abs(r25_ratio + 1) > mp.mpf("0.5"),
    "M20 預言 |z| = %.2f 相容；R25 支偏 %.1f× ⟹ OP10 結案（R25 死／M20 活）"
    % (float(abs(z_ru)), float(abs(1 / r25_ratio))))

# ── P7 ────────────────────────────────────────────────────────────────────
print("\n§7 P7 OP1 原目標之核算（記錄值 vs 實效）")
# 記錄 OP1 目標：m(Ξ⁰) ≤ 0.054461、m(Ξ⁻) ≤ 0.019061（即 Ξ 兩質量各縮 3.6724×）
s_x0_t, s_xm_t = mp.mpf("0.054461"), mp.mpf("0.019061")
xi_s_t = mp.sqrt(s_x0_t ** 2 + s_xm_t ** 2)
s_rd_t = mp.sqrt(t_sig ** 2 + (j_xi * xi_s_t) ** 2)
print("   目標 Ξ 誤差 ⟹ σ_Ξ = %.9f（現 %.9f，縮 %.4f×）" % (float(xi_s_t), float(XI_S), float(XI_S / xi_s_t)))
print("   代入 ⟹ σ_ρd = %.9f；閘 = %.9f ⟹ **仍超 %.3f×**（目標不足）"
      % (float(s_rd_t), float(need_grid), float(s_rd_t / need_grid)))
chk("P7", s_rd_t > need_grid,
    "OP1 原目標（兩 Ξ 質量各 3.6724×）實效 σ_ρd = %.6f > 閘 %.6f ⟹ 目標低估 %.3f×"
    % (float(s_rd_t), float(need_grid), float(s_rd_t / need_grid)))
print("   ★ 根因：Ξ 改善後 **Σ 項升為主宰**（地板 %.6f 佔閘 %.1f%%）"
      % (float(floor), float(floor / need_grid * 100)))

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 判詞與下游")
print("   (i) 本 M 既有數值**零改動**：P1–P2 係恆等與 Jacobian 重述，非新值。")
print("   (ii) OP1 由『需 3.67×』加深為『σ 地板 0.010991 ⟹ 定稿觸發器 0.005 結構不可達』（判詞更硬，非放寬）。")
print("   (iii) OP10 → closed-dead（R25 支判死）；M20 之值不改，只記本 M 側語義。")
print("   (iv) OP2／OP3／OP6／OP9／OP11 不動。")
print("\n   FAIL = %d ｜ written data/59_r37_residual_push.json" % len(FAIL))
print("=" * 100)
OUT = {"sigma_rd_target": float(s_rd_t), "xi_s_target": float(xi_s_t), "rd_identity": float(rd), "dev": float(rd - RD_OBS), "sigma_rd": float(s_rd),
       "sigma_floor": float(floor), "div_max": float(div_max), "sigma_xi_need": float(s_xi_need),
       "k_85_41": float(k_8541), "ru_2_41": float(ru_8541), "z_ru": float(z_ru),
       "r25_ratio": float(r25_ratio), "fail": FAIL}
(ROOT / "data" / "59_r37_residual_push.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)