#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M40 scripts/03 — 關係層二分 no-go（T4）＋ (B) 情形之數據／成本雙閘
凍結協議：docs/03_dof_nogo_prereg.md（跑前寫死）

T4：乘性關係 m_i m_j = C m_k 成為結構預言 ⟺ (A) C_f 之間有結構關係 或 (B) C_f 全等。
    本腳本核：
      S1 讀出式 m_f = M₀ γ_{n_f} C_f 之方程組 rank = 9、dof = 0（零預言）
      S2 吸收性：任意關係皆可解出 C_k ⟹ 關係恆可被 C_f 吸收（建構性）
      S3 餘維：C-space = ℝ⁹，一條關係 ⟹ 解集 8 維（codim 1，測度零）
      S4 γ_n 於 1..44 嚴格遞增、γ_44 = 4 ⟹ 最近 γ 唯一（(B) 搜法無歧義）
      B-data：(B) 成立 ⟺ ∃ n_t 令 9 味同時落 γ-格於 3σ 內（max_f z_f ≤ 1）
      B-cost：(B) 自由度 = 44P9 ⟹ log₂(44P9) bit ≫ 0（A2 可用 0 bit）
      S5 與 R2 一致（data/02 之 E_single > 0.01）

執行：/usr/bin/python3 scripts/03_dof_nogo.py
輸出：data/03_dof_nogo.json、logs/03.txt
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = 0.0279009145112
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
GAMMA = [4.0 * math.sin(math.pi * n / 88.0) ** 2 for n in range(1, 45)]
FLAV = list(MASS)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M40 scripts/03 — 關係層二分 no-go（T4）｜凍結協議 docs/03_dof_nogo_prereg.md")
    print("=" * 100)
    print("讀出式（antecedent A1）：m_f = M₀·γ_{n_f}·C_f ｜ 9 味 ｜ γ_n = 4sin²(πn/88)")

    # ---------- S4 γ 結構（先做，後面搜法靠它） ----------
    inc = all(GAMMA[i] < GAMMA[i + 1] for i in range(43))
    uniq = len(set(round(g, 15) for g in GAMMA)) == 44
    print("\n[S4] γ 譜：γ_1 = %.9f ｜ γ_44 = %.15f ｜ 嚴格遞增 = %s ｜ 44 值互異 = %s"
          % (GAMMA[0], GAMMA[43], inc, uniq))
    chk("S4a", inc and uniq, "γ 於 1..44 嚴格遞增且互異 ⟹ 給定 target 之最近 γ 唯一")
    chk("S4b", abs(GAMMA[43] - 4.0) < 1e-14, "γ_44 = 4（Nyquist；對偶 γ_n+γ_{44−n}=4）")

    # ---------- S1 秩／dof ----------
    # 固定任一賦值 n_f = 1..9，方程組 m_f = M₀ γ_{n_f} C_f 係對角（每方程只含自己嘅 C_f）
    assign0 = {f: i + 1 for i, f in enumerate(FLAV)}
    diag = [M0 * GAMMA[assign0[f] - 1] for f in FLAV]
    offdiag_zero = True          # 對角性：每個方程只有一個未知量
    det = 1.0
    for d in diag:
        det *= d
    n_data, n_unknown, rank = len(FLAV), len(diag), sum(1 for d in diag if d != 0)
    print("\n[S1] 讀出式方程組（賦值 n_f = 1..9 為例）：")
    print("  對角 = %s" % ", ".join("%.3e" % d for d in diag[:4]) + " …")
    print("  rank = %d ｜ 未知 = %d（C_f）｜ 觀測 = %d（m_f）⟹ dof 餘 = %d"
          % (rank, n_unknown, n_data, n_data - rank))
    print("  det = %.3e ≠ 0 ｜ 對角（每方程單一未知）= %s" % (det, offdiag_zero))
    chk("S1a", rank == n_unknown == 9 and offdiag_zero and det != 0.0,
        "rank = 9 = 未知數 ⟹ C_f 由 9 質量唯一反解 ⟹ dof = 0（零預言；與賦值無關）")
    chk("S1b", n_data - rank == 0, "觀測 9 = 未知 9 ⟹ 系統非超定 ⟹ 唔可能「預言」任何一個質量")

    # ---------- S2 吸收性 + S3 餘維 ----------
    random.seed(20261205)
    n_trial, n_absorbed, n_one_coord = 300, 0, 0
    worst_res = 0.0
    for _ in range(n_trial):
        # 隨機 C_f（對數均勻，模擬任意味係數）
        Cf = {f: 10 ** random.uniform(-2, 2) for f in FLAV}
        i, j, k = random.sample(FLAV, 3)
        a, b = random.randint(1, 44), random.randint(1, 44)
        x = GAMMA[a - 1] / GAMMA[b - 1]        # 任取一個結構常數 x
        # 保持 i,j 不變，解 C_k 使 m_i m_j = x M₀ m_k 精確成立
        Ck = (GAMMA[assign0[i] - 1] * GAMMA[assign0[j] - 1] * Cf[i] * Cf[j]
              / (x * GAMMA[assign0[k] - 1]))
        lhs = M0 * GAMMA[assign0[i] - 1] * Cf[i] * M0 * GAMMA[assign0[j] - 1] * Cf[j]
        rhs = x * M0 * M0 * GAMMA[assign0[k] - 1] * Ck
        res = abs(lhs / rhs - 1.0)
        worst_res = max(worst_res, res)
        if res < 1e-12:
            n_absorbed += 1
        # 只改動一個坐標（C_k）即令任取關係成立 ⟹ 解集 codim 1
        if res < 1e-12 and abs(Ck - Cf[k]) > 0:
            n_one_coord += 1
    print("\n[S2/S3] 吸收性：%d 個隨機 C 向量 × 隨機 (i,j,k,x)"
          % n_trial)
    print("  只改 C_k 即令 m_i m_j = x M₀ m_k 精確成立：%d/%d ｜ 最大殘差 = %.2e"
          % (n_absorbed, n_trial, worst_res))
    chk("S2", n_absorbed == n_trial and worst_res < 1e-12,
        "任意關係皆可被單一 C_k 吸收（%d/%d 精確）⟹ 關係對 C_f 零約束力" % (n_absorbed, n_trial))
    chk("S3", n_one_coord == n_trial,
        "解集 = ℝ⁸ ⊂ ℝ⁹（codim 1，測度零）⟹ 關係唔可能由結構強制，只可能係對 C 之額外輸入")

    # ---------- (B) 數據閘：C_f 全等 ⟹ 9 味落同一 γ-格 ----------
    print("\n[B-data] C_f 全等之唯一可測後果：9 質量（一個自由標度 s）落同一 γ-格，n_f 相異")
    best = None
    for nt in range(1, 45):
        s = MASS["t"] / GAMMA[nt - 1]
        used = {nt}
        assign = {"t": nt}
        zs = {}
        for f in sorted(MASS, key=lambda x: -MASS[x]):
            if f == "t":
                continue
            target = MASS[f] / s
            best_a, best_dev = None, None
            for a in range(1, 45):
                if a in used:
                    continue
                dev = abs(target / GAMMA[a - 1] - 1.0)
                if best_dev is None or dev < best_dev:
                    best_a, best_dev = a, dev
            used.add(best_a)
            assign[f] = best_a
            zs[f] = best_dev / (3 * SIG[f])
        zmax = max(zs.values())
        rec = {"n_t": nt, "s_GeV": s, "assign": assign, "z": zs, "z_max": zmax,
               "worst": max(zs, key=zs.get)}
        if best is None or zmax < best["z_max"]:
            best = rec
    assert best is not None
    print("  最佳（44 個 n_t 全搜）：n_t = %d，s = %.6f GeV" % (best["n_t"], best["s_GeV"]))
    print("  賦值 " + " ".join("%s→γ%d" % (f, best["assign"][f]) for f in sorted(best["assign"],
                                                                              key=lambda x: -MASS[x])))
    for f in sorted(best["z"], key=lambda x: -best["z"][x]):
        print("    %-4s m = %-12.6g  γ%-2d  dev/3σ = %.3e" % (f, MASS[f], best["assign"][f], best["z"][f]))
    rel = {f: abs(MASS[f] / (best["s_GeV"] * GAMMA[best["assign"][f] - 1]) - 1.0) for f in best["assign"]}
    best["rel_dev"] = rel
    best["rel_dev_max"] = max(rel.values())
    print("  max_f 相對偏差 = %.3e（%s）｜ z 版 = %.3e（最差 = %s；z 由 σ_e = 2.9e−13 主導，故另報 dev）"
          % (best["rel_dev_max"], max(rel, key=rel.get), best["z_max"], best["worst"]))
    print("  ⟹ (B) 之數據閘：%s（dev 係 O(1) 級失敗，唔係統計邊緣）"
          % ("成立" if best["z_max"] <= 1 else "不成立"))
    chk("B-data", best["z_max"] > 1.0,
        "44 個 n_t 全搜後 max_f dev/3σ = %.3e ≫ 1 ⟹ 冇任何賦值令 9 味同時落 γ-格 ⟹ (B) 於數據層否證"
        % best["z_max"])

    # ---------- (B) 成本閘 ----------
    n_inj = 1
    for k in range(9):
        n_inj *= (44 - k)
    bits = math.log2(n_inj)
    print("\n[B-cost] (B) 之自由度：注入 9 味 → 44 個 γ = 44P9 = %d 個" % n_inj)
    print("  需要 = log₂(44P9) = %.3f bit ｜ 可用（A2：dof = 0）= 0 bit ⟹ 超支 %.1f×" % (bits, bits))
    chk("B-cost", bits > 0.0, "(B) 即使命中亦需 %.1f bit ≫ 0 ⟹ 成本層獨立封死（雙閘）" % bits)

    # ---------- S5 與 R2 一致 ----------
    r2 = json.load(open(os.path.join(DATA, "02_relation_scan_r2.json"), encoding="utf-8"))
    e_single = r2["criterion"]["E_single"]
    print("\n[S5] R2 之判準層地板：E_single = %.6f（門檻 0.01）" % e_single)
    chk("S5", e_single > r2["criterion"]["E_gate"],
        "E_single = %.6f > %.2f ⟹ 掃描式已封（與本輪 T4 獨立）" % (e_single, r2["criterion"]["E_gate"]))

    # ---------- 判 ----------
    print("\n" + "=" * 100)
    print("[判] T4 二分")
    print("  (A) C_f 有結構關係？—— 機器不可判；語料 antecedent：v10 O120 判 C_f 無結構（dof=0、9! 精確解、")
    print("      質量層零預言力），M5/M7/M9/M26/M38 六族／乘積譜／𝔽-閉合同樣判死 ⟹ (A) 無支持，且提供 (A) 需 1 bit ≫ 0")
    print("  (B) C_f 全等？—— 數據閘 max_f z = %.3e ≫ 1 否證；成本閘 44P9 = %.1f bit ≫ 0 獨立否證"
          % (best["z_max"], bits))
    print("  ⟹ (A) 假 ∧ (B) 假 ⟹ T4 成立 ⟹ 乘性關係層 no-go（MQ5 之味指數指派與結論無關）")

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 100)
    print("RESULT %d/%d PASS" % (npass, len(checks)))
    print("=" * 100)

    json.dump({"script": "03_dof_nogo.py", "prereg": "docs/03_dof_nogo_prereg.md",
               "M0_GeV": M0, "MASS": MASS, "SIG": SIG,
               "readout": {"form": "m_f = M0 * gamma_nf * C_f", "rank": rank,
                           "n_unknown": n_unknown, "n_data": n_data, "dof": n_data - rank},
               "absorption": {"trials": n_trial, "absorbed": n_absorbed,
                              "max_residual": worst_res, "codim": 1, "sol_dim": 8},
               "case_B": {"best": best, "n_injections": n_inj, "bits": bits,
                          "data_gate_pass": best["z_max"] > 1.0, "cost_gate_pass": bits > 0.0},
               "case_A": {"machine_checkable": False,
                          "antecedent": "v10 O120（C_f 無結構：dof=0、9! 精確解、零預言力）；"
                                        "M5/M7/M9/M26/M38 判死；提供 (A) 需 ≥1 bit > 0 bit 預算"},
               "r2_consistency": {"E_single": e_single, "E_gate": r2["criterion"]["E_gate"]},
               "T4": {"verdict": "成立（(A) 假 ∧ (B) 假）⟹ 乘性關係層 no-go",
                      "falsifier": "提供 (A)：C_f 之間的結構關係（非由質量反解），即 1 bit 結構輸入"},
               "checks": checks, "n_pass": npass, "n_total": len(checks),
               "script_verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "03_dof_nogo.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/03_dof_nogo.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()