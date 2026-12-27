#!/usr/bin/env python3
"""M65 scripts/00_audit_verify.py — 四件套審計器：重跑 01–03、逐字節比對 logs、核 data 自洽。

用法：/usr/bin/python3 scripts/00_audit_verify.py
預期：三支皆 EXIT 0、stdout 與 logs 逐字相同、data n_pass == n_total、0 FAIL
"""
import os
import sys

sys.dont_write_bytecode = True
import json
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGS = os.path.join(ROOT, "logs")
DATA = os.path.join(ROOT, "data")

SCRIPTS = [
    ("01_r1_charge.py", "01_r1_charge.txt", "01_r1_charge.json"),
    ("02_r2_lambda_mix.py", "02_r2_lambda_mix.txt", "02_r2_lambda_mix.json"),
    ("03_r3_sector_count.py", "03_r3_sector_count.txt", "03_r3_sector_count.json"),
    ("04_r4_generic_interface.py", "04_r4_generic_interface.txt", "04_r4_generic_interface.json"),
    ("05_r5_stability_dofs.py", "05_r5_stability_dofs.txt", "05_r5_stability_dofs.json"),
    ("06_r6_second_witness_saddle.py", "06_r6_second_witness_saddle.txt", "06_r6_second_witness_saddle.json"),
    ("07_r7_null_vev_escape.py", "07_r7_null_vev_escape.txt", "07_r7_null_vev_escape.json"),
    ("08_r8_stationary_completeness.py", "08_r8_stationary_completeness.txt",
     "08_r8_stationary_completeness.json"),
    ("09_r9_invariant_ratio.py", "09_r9_invariant_ratio.txt", "09_r9_invariant_ratio.json"),
    ("10_r10_dim6_phase.py", "10_r10_dim6_phase.txt", "10_r10_dim6_phase.json"),
    ("11_r11_general_stationary.py", "11_r11_general_stationary.txt", "11_r11_general_stationary.json"),
    ("12_r12_unsaturated_stability.py", "12_r12_unsaturated_stability.txt",
     "12_r12_unsaturated_stability.json"),
    ("13_r13_energy_boundedness.py", "13_r13_energy_boundedness.txt",
     "13_r13_energy_boundedness.json"),
    ("14_r14_bounded_pd_family.py", "14_r14_bounded_pd_family.txt",
     "14_r14_bounded_pd_family.json"),
    ("15_r15_basis_map_m57.py", "15_r15_basis_map_m57.txt",
     "15_r15_basis_map_m57.json"),
    ("16_r16_renumeration.py", "16_r16_renumeration.txt",
     "16_r16_renumeration.json"),
    ("17_r17_charge_direction.py", "17_r17_charge_direction.txt",
     "17_r17_charge_direction.json"),
    ("18_r18_rc_reduction.py", "18_r18_rc_reduction.txt",
     "18_r18_rc_reduction.json"),
    ("19_r20_field_uniqueness.py", "19_r20_field_uniqueness.txt",
     "19_r20_field_uniqueness.json"),
    ("20_r21_spectra_recheck.py", "20_r21_spectra_recheck.txt",
     "20_r21_spectra_recheck.json"),
    ("21_r22_permanent_input.py", "21_r22_permanent_input.txt",
     "21_r22_permanent_input.json"),
]

fails = []


def check(name, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))
    if not cond:
        fails.append(name)


for script, logname, dataname in SCRIPTS:
    p = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=ROOT,
                       capture_output=True, text=True)
    check("A1 %s EXIT 0" % script, p.returncode == 0, p.returncode)
    out = p.stdout
    logpath = os.path.join(LOGS, logname)
    log = open(logpath, encoding="utf-8").read()
    check("A2 %s stdout == logs/%s (byte-identical)" % (script, logname), out == log,
          "len out=%d log=%d" % (len(out), len(log)))
    check("A3 %s no FAIL lines" % script, "[FAIL]" not in out)
    datapath = os.path.join(DATA, dataname)
    d = json.load(open(datapath, encoding="utf-8"))
    check("A4 %s data n_pass == n_total (%d/%d)" % (dataname, d["n_pass"], d["n_total"]),
          d["n_pass"] == d["n_total"] and d["n_total"] > 0)
    check("A5 %s SUMMARY line matches data" % script,
          ("SUMMARY: %d/%d PASS" % (d["n_pass"], d["n_total"])) in out)

# key verdict numbers (cross-file consistency)
d1 = json.load(open(os.path.join(DATA, "01_r1_charge.json"), encoding="utf-8"))
d2 = json.load(open(os.path.join(DATA, "02_r2_lambda_mix.json"), encoding="utf-8"))
d3 = json.load(open(os.path.join(DATA, "03_r3_sector_count.json"), encoding="utf-8"))
d4 = json.load(open(os.path.join(DATA, "04_r4_generic_interface.json"), encoding="utf-8"))
d5 = json.load(open(os.path.join(DATA, "05_r5_stability_dofs.json"), encoding="utf-8"))
d6 = json.load(open(os.path.join(DATA, "06_r6_second_witness_saddle.json"), encoding="utf-8"))
d7 = json.load(open(os.path.join(DATA, "07_r7_null_vev_escape.json"), encoding="utf-8"))
d8 = json.load(open(os.path.join(DATA, "08_r8_stationary_completeness.json"), encoding="utf-8"))
d9 = json.load(open(os.path.join(DATA, "09_r9_invariant_ratio.json"), encoding="utf-8"))
d10 = json.load(open(os.path.join(DATA, "10_r10_dim6_phase.json"), encoding="utf-8"))
d11 = json.load(open(os.path.join(DATA, "11_r11_general_stationary.json"), encoding="utf-8"))
d12 = json.load(open(os.path.join(DATA, "12_r12_unsaturated_stability.json"), encoding="utf-8"))
d13 = json.load(open(os.path.join(DATA, "13_r13_energy_boundedness.json"), encoding="utf-8"))
d14 = json.load(open(os.path.join(DATA, "14_r14_bounded_pd_family.json"), encoding="utf-8"))
d15 = json.load(open(os.path.join(DATA, "15_r15_basis_map_m57.json"), encoding="utf-8"))
d16 = json.load(open(os.path.join(DATA, "16_r16_renumeration.json"), encoding="utf-8"))
d17 = json.load(open(os.path.join(DATA, "17_r17_charge_direction.json"), encoding="utf-8"))
d18 = json.load(open(os.path.join(DATA, "18_r18_rc_reduction.json"), encoding="utf-8"))
d19 = json.load(open(os.path.join(DATA, "19_r20_field_uniqueness.json"), encoding="utf-8"))
d20 = json.load(open(os.path.join(DATA, "20_r21_spectra_recheck.json"), encoding="utf-8"))
d21 = json.load(open(os.path.join(DATA, "21_r22_permanent_input.json"), encoding="utf-8"))
check("B1 T1 verdict q_phi = 1 (mod 2)", d1["verdict"]["q_phi_min"] == 1 and d1["verdict"]["q_phi_mod2"] == 1)
check("B2 T2 verdict lambda_mix = 0 (as recorded in R2)", d2["verdict"]["lambda_mix"].startswith("0"))
check("B3 T3 log2 5 = 2.321928094887362", abs(d3["log2_5"] - 2.321928094887362) < 1e-12)
check("B4 gate totals (15,14,8,13,10,8,12,7,8,6,5,4,4,6,8,6,6,5,9,8,5)",
      (d1["n_total"], d2["n_total"], d3["n_total"], d4["n_total"], d5["n_total"], d6["n_total"],
       d7["n_total"], d8["n_total"], d9["n_total"], d10["n_total"], d11["n_total"], d12["n_total"],
       d13["n_total"], d14["n_total"], d15["n_total"], d16["n_total"], d17["n_total"], d18["n_total"],
       d19["n_total"], d20["n_total"], d21["n_total"])
      == (15, 14, 8, 13, 10, 8, 12, 7, 8, 6, 5, 4, 4, 6, 8, 6, 6, 5, 9, 8, 5))
check("B5 total gates 167",
      sum(d["n_total"] for d in (d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12, d13, d14, d15,
                                 d16, d17, d18, d19, d20, d21)) == 167)
check("B6 R4 correction recorded: lambda_mix conditional", d4["verdict"]["lambda_mix"].startswith("conditional"))
check("B7 R5: witness stable + dim-4 residual dof = 1",
      d5["verdict"]["R_f"].startswith("witness is a local minimum") and d5["dim4_dof"]["free"] == 1)
check("B8 R6: R4-G5 witness is a saddle",
      d6["verdict"]["R4_G5"].startswith("SADDLE") and d6["verdict"]["d_ne_0"].startswith("stable minima exist"))
check("B9 R7: null-VEV escape open + B = 2I - J/3 label corrected",
      d7["verdict"]["R_b"].startswith("escape OPEN") and d7["B_formula"]["diag"] == "5/3"
      and d7["B_formula"]["off"] == "-1/3")
check("B10 R8: stationary branches complete (3) and residual dof corrected to 2",
      d8["verdict"]["dof"] == "2" and d8["dof"]["dim"] == 2
      and d8["verdict"]["completeness"].startswith("3 branches"))
check("B11 R9: dim Inv^(2,2) = 6 reproduced; R-b input-gated",
      d9["dim_inv22"] == "6" and d9["verdict"]["R_b"].startswith("input-gated"))
check("B12 R10: dim-6 phase split (odd 30 / even 15) and R-j classified",
      d10["odd"] == 30 and d10["even"] == 15 and d10["verdict"]["R_j"].startswith("classified"))
check("B13 R11: unsaturated stationary point exists (x != y) and general dim = 4",
      d11["example"]["x"] != d11["example"]["y"] and d11["dimension"]["general"] == 4
      and d11["verdict"]["R_k"].startswith("closed"))
check("B14 R12: R11 example is a saddle; unsaturated PD minima exist (75/720)",
      d12["scan"]["counts"]["PD(min)"] == 75 and d12["scan"]["total"] == 720
      and "saddle" in d12["verdict"]["R_n"])
check("B15 R13: quartic boundedness fails at the PD example; 0 PD+bounded in grid; V = -125/2 > -123",
      d13["pd_example"]["bounded"] is False
      and d13["scan"]["quadrants"]["PD+bounded"] == 0
      and d13["pd_example"]["V"] == "-125/2")
check("B16 R14: bounded PD unsaturated family exists (x/y = 2, B > 1/615); R13 0/720 is a grid artefact",
      d14["family"]["ratio"] == "x/y = 2" and d14["family"]["B_threshold"] == "1/615"
      and d14["verdict"]["R_p"].startswith("YES"))
check("B17 R15: basis map built; my eta^2 ratio in M57 basis = 996007/647700 (matches M57)",
      d15["mine_in_m57"]["ratio"] == "996007/647700" and d15["m57"]["ratio"] == "996007/647700"
      and d15["verdict"]["R_m"].startswith("R-m closed"))
check("B18 R16: subgroup count 59; m5=1 natural sets = 4 (20,12,10,6); 44-point min m5 = 2",
      d16["subgroup_total"] == 59 and d16["m5_one_indices"] == [20, 12, 10, 6]
      and min(d16["m5_sums"]) == 2 and len(d16["multisets"]) == 15)
check("B19 R17: commutant dim 1 (scalar); Aut(C88)=176; R-c rewritten as Schur direction no-go",
      d17["commutant_dim"] == 1 and d17["scalar_commutant"] is True and d17["aut_c88"] == 176
      and d17["verdict"]["R_c"].startswith("R-c rewritten"))
check("B20 R18: q=0 gives (4,8,20); deg3 neutral = 0 <=> q != 0; R-c pinned to K8's phi->-phi",
      d18["table"]["0"] == [4, 8, 20] and d18["table"]["1"] == [2, 0, 14]
      and d18["verdict"]["R_c"].startswith("R-c pinned"))

check("B21 R20: V5 defined over Q (integral 6-point model) and dim End over Q = 1; character field = Q(sqrt5)",
      d19["commutant_dim_Q"] == 1 and d19["chi5_distribution"] == {"-1": 20, "0": 24, "1": 15, "5": 1}
      and d19["same_field_n_le_200"] == [5, 20, 45, 80, 125, 180]
      and d19["verdict"]["field"].startswith("Q(sqrt5) is NOT the field of definition"))

check("B22 R21: M57 R28 rechecked (Petersen lambda 2, K6 6, icosahedron 6, dodecahedron 2); V5 mult 1 in all carriers",
      d20["hits"] == {"S3": 1, "D5": 1, "C5": 2, "C3": 2}
      and all(v == "1" for v in d20["v5_multiplicity"].values())
      and d20["verdict"]["recheck"].startswith("M57 R28 rechecked"))

check("B23 R22: R-c closed as permanent input: det rho5 = {1}, derived subgroup of A5 has order 60, Aut(C88)=176",
      d21["det_values"] == ["1"] and d21["derived_order"] == 60 and d21["aut_c88"] == 176
      and d21["verdict"]["R_c"].startswith("R-c closed as PERMANENT INPUT"))

# no __pycache__ residue
pyc = []
for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT)):
    if "__pycache__" in dirpath.split(os.sep):
        pyc.append(dirpath)
check("C1 no __pycache__ residue", len(pyc) == 0, pyc)

print("AUDIT: %s (%d FAIL)" % ("PASS" if not fails else "FAIL", len(fails)))
sys.exit(0 if not fails else 1)
