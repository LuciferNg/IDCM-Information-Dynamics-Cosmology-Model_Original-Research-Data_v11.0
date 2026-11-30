#!/usr/bin/python3
"""M17 / 07 — 判詞裝配：三通道逐項判死 ＋ 11 異常逐項狀態

輸入（全部本記錄自家產物）:
  03_baseline.json（觀測）｜04_null.json（遮罩 GRF null）｜
  05_a5_invariant.json（群論結構）｜06_master.json（MASTER 無偏校正）
外部輸入（明標）: κ₃ 之 9 點預言與 full-sky sd —— M22 docs/12 §二 交付，本 M 未重導。

判準（docs/01 §3 凍結）:
  通道 1 f：模型 f≡0；以 06 之 MASTER null 求「模型值 0」之 z ⟹ z 即模型被否證之顯著度
  通道 2 κ₃：逐 ℓ |z| > 2.77（Bonferroni α=0.05/9，雙尾）⟹ 該 ℓ 判死；並聯 χ² > 16.919
  通道 3 零位帶（ℓ=7..29，10 個）：模型 C_ℓ=0；z = C_ℓ^corr / sd(null corr)；z > 2.81（α=0.05/10）⟹ 判死
禁項：任何極值化（look-elsewhere）、R²⁷/σ²_16 絕對值作判據

產物: data/07_verdicts.json, data/run_07_verdicts.log
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_m17 as L  # noqa: E402

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"

# --- 外部輸入（M22 docs/12 §二、docs/08）：κ₃ 點預言 ＋ 全天空 GRF sd ---
K3_PRED = {6: 0.169754, 10: 0.093968, 12: 0.099039, 16: -0.030804, 18: 0.069251,
           20: 0.047672, 22: 0.007839, 24: 0.051914, 26: 0.007698}
K3_SD_M22 = {6: 0.04033, 10: 0.02149, 12: 0.01703, 16: 0.01157, 18: 0.00992,
             20: 0.00855, 22: 0.00749, 24: 0.00662, 26: 0.00592}

Z_BONF_K3 = 2.77     # α=0.05/9 雙尾
Z_BONF_ZB = 2.81     # α=0.05/10 雙尾
CHI2_CRIT = 16.919   # 9 dof, α=0.05

# --- 11 異常（P4/docs/33 §二 之觀測清單；v11 狀態由本 M 判定）---
ANOM = [
    ("A1", "半球功率不對稱（dipolar modulation）", "無"),
    ("A2", "小尺度功率分佈對齊", "無"),
    ("A3", "非高斯冷斑", "無（A3 假說已撤回）"),
    ("A4", "大尺度低功率（S½）", "部分：f 通道"),
    ("A5", "四極-八極對齊", "無"),
    ("A6", "宇稱不對稱（R²⁷）", "形式有、判準無"),
    ("A7", "低四極", "無"),
    ("A8", "缺乏大角度相關（C(π)）", "部分：f 通道"),
    ("A9", "低方差（σ²_16）", "無絕對預言"),
    ("A10", "point-parity / mirror-parity", "無判準"),
    ("A11", "dipole", "無"),
]

checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def main():
    b = json.loads((DATA / "03_baseline.json").read_text())
    n4 = json.loads((DATA / "04_null.json").read_text())
    n5 = json.loads((DATA / "05_a5_invariant.json").read_text())
    n6 = json.loads((DATA / "06_master.json").read_text())

    chk("inputs_present", all(k in b for k in ("channel_f", "channel_kappa3")),
        "03/04/05/06 全部可讀")
    chk("structural_zero", abs(float(n5["dim_invariant"]["2"])) < 1e-8,
        f"dim Inv_2={n5['dim_invariant']['2']:.2e}（CQ2 群論必然：ℓ≤5 功率 0）")

    # ---------- 通道 1：f ----------
    f_obs = float(b["channel_f"]["f"])
    z_model0 = float(n6["z_model0_vs_corrected_null"])
    z_obs = float(n6["z_obs_vs_corrected_null"])
    f_corr = float(n6["f_corrected"])
    ch = {"channel": "f",
          "model_value": 0.0,
          "obs_pseudo": f_obs, "obs_corrected": f_corr,
          "null_corrected_mean": float(n6["f_null_corrected"]["mean"]),
          "null_corrected_sd": float(n6["f_null_corrected"]["sd"]),
          "z_model_vs_null": z_model0, "z_obs_vs_null": z_obs,
          "p_model_f0": float(n6["p_model_f0"]),
          "verdict": "模型 f≡0 被否證" if abs(z_model0) > 3 else "未達否證門檻",
          "kill_sigma": abs(z_model0)}
    chk("f_model_killed", abs(z_model0) > 3.0,
        f"z(模型 f=0) = {z_model0:.3f}σ；觀測 f_corr={f_corr:.6f} 距 null 中心 {z_obs:.3f}σ")

    # ---------- 通道 2：κ₃ ----------
    k3 = {}
    chi2 = 0.0
    for l in L.KAPPA3_ELLS:
        obs = float(b["channel_kappa3"][str(l)]["kappa3"])
        pred = K3_PRED[l]
        sd_m = float(n4["kappa3"][str(l)]["sd"])
        sd_e = K3_SD_M22[l]
        z_m = (obs - pred) / sd_m
        z_e = (obs - pred) / sd_e
        chi2 += z_m ** 2
        k3[str(l)] = {"obs": obs, "pred_external": pred, "sd_null_masked": sd_m,
                      "sd_m22_fullsky": sd_e, "z_masked": z_m, "z_m22": z_e,
                      "killed_bonf": bool(abs(z_m) > Z_BONF_K3)}
    n_kill = sum(1 for v in k3.values() if v["killed_bonf"])
    chk("kappa3_joint_chi2", chi2 > CHI2_CRIT,
        f"χ²(diag, 9 dof) = {chi2:.3f} > {CHI2_CRIT}；逐 ℓ Bonferroni 判死 = {n_kill}/9")
    ch_k3 = {"channel": "kappa3", "per_ell": k3, "chi2": chi2,
             "chi2_crit": CHI2_CRIT, "n_killed": n_kill,
             "verdict": ("模型 κ₃ 點預言被否證" if (chi2 > CHI2_CRIT or n_kill > 0)
                         else "未達否證門檻")}

    # ---------- 通道 3：零位帶 ----------
    zb = {}
    n_kill_zb = 0
    for l in [x for x in L.ZERO_BAND if x >= 7]:
        c_obs = float(n6["cl_corrected"][str(l)])
        sd = float(n6["cl_null_corrected_sd"][str(l)])
        z = c_obs / sd
        killed = bool(z > Z_BONF_ZB)
        n_kill_zb += int(killed)
        zb[str(l)] = {"cl_corrected": c_obs, "sd_null": sd, "z": z, "killed_bonf": killed}
    chk("zero_band_reported", len(zb) == 10, f"ℓ=7..29 共 {len(zb)} 個：判死 {n_kill_zb}")
    ch_zb = {"channel": "zero_band", "per_ell": zb, "n_killed": n_kill_zb,
             "verdict": ("模型零位帶被否證" if n_kill_zb > 0 else "未達否證門檻")}

    # ---------- 11 異常逐項 ----------
    verdict_map = {
        "A4": ("f 通道：模型 ℓ≤5 恰零 ⟹ f≡0", ch["verdict"] + f"（{abs(z_model0):.2f}σ）"),
        "A8": ("f 通道（同 A4；C(π) 需 B2 不作判據）", ch["verdict"] + f"（{abs(z_model0):.2f}σ）"),
        "A6": ("R²⁷：M22 判無點預言、C_ℓ 對鏡像全盲", "🔴 不可判（不作判據）"),
        "A9": ("σ²_16 絕對值須外部歸一；比值帶屬 convention 函數", "🔴 不可判（不作判據）"),
    }
    anomalies = []
    for code, desc, pred in ANOM:
        if code in verdict_map:
            pred_txt, verdict = verdict_map[code]
        elif code == "A10":
            pred_txt, verdict = "無判準（與 A6 同源）", "🔴 不可判"
        else:
            pred_txt, verdict = "無預言（v11 無對應常數）", "🔴 零預言"
        anomalies.append({"code": code, "desc": desc, "prediction": pred_txt,
                          "verdict": verdict})
    n_pred = sum(1 for a in anomalies if "零預言" not in a["verdict"] and "不可判" not in a["verdict"])
    chk("anomaly_table", len(anomalies) == 11 and n_pred >= 1,
        f"11 項；有可判預言 = {n_pred} 項（A4/A8，同一 f 通道）")

    npass = sum(1 for c in checks if c["ok"])
    out = {"date": "2026-11-30",
           "channels": {"f": ch, "kappa3": ch_k3, "zero_band": ch_zb},
           "anomalies": anomalies,
           "external_inputs": {"kappa3_pred": {str(k): v for k, v in K3_PRED.items()},
                               "kappa3_sd_m22": {str(k): v for k, v in K3_SD_M22.items()},
                               "source": "M22 docs/12 §二、docs/08（本 M 未重導）"},
           "criteria": {"z_bonf_k3": Z_BONF_K3, "z_bonf_zb": Z_BONF_ZB,
                        "chi2_crit": CHI2_CRIT},
           "own_checks": {"script": "07_verdicts", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "07_verdicts.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_07_verdicts.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
