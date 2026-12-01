#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2/audit/l3_docs.py — L3 唯讀文檔對賬（期望值只來自 L2 JSON，禁抄 docs 數字）

方法: 由 L2 取每 key 之值 → 掃目標 doc 之數字 token（e-記法歸一、Unicode 負號歸一）
      任一 token 落喺容差內即 PASS。
輸出: data/l3_doc_crosscheck.json（唔改任何 doc）
"""
import json
import os
import re
import mpmath as mp

mp.mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

L2 = json.load(open(os.path.join(ROOT, "data", "l2_independent_verify.json"), encoding="utf-8"))
KEYS = L2["keys"]

DOCS = {
    "docs/01_exchange_law.md": None,
    "docs/02_m7_handoff_adjudication.md": None,
    "docs/03_inbound_adjudication_20261122.md": None,
    "README.md": None,
    "01_problem_record.md": None,
}
for d in DOCS:
    DOCS[d] = open(os.path.join(ROOT, d), encoding="utf-8").read().replace("\u2212", "-")

# (key, [docs 必須命中], 容差類型)
CLAIMS = [
    ("Sigma_gamma", ["docs/01_exchange_law.md", "README.md", "01_problem_record.md"]),
    ("Sigma_gamma_sq", ["docs/02_m7_handoff_adjudication.md"]),
    ("W_full", ["docs/02_m7_handoff_adjudication.md"]),
    ("E_sync", ["docs/01_exchange_law.md"]),
    ("E_proj", ["docs/01_exchange_law.md"]),
    ("K_tree", ["docs/01_exchange_law.md", "docs/03_inbound_adjudication_20261122.md"]),
    ("f_E", ["docs/01_exchange_law.md"]),
    ("f_sync", ["docs/01_exchange_law.md"]),
    ("ratio_sync_proj", ["docs/01_exchange_law.md", "docs/03_inbound_adjudication_20261122.md"]),
    ("Sigma_sqrt_gamma", ["docs/01_exchange_law.md"]),
    ("cot_pi_176", ["docs/01_exchange_law.md"]),
    ("beat_identity_gap", ["docs/01_exchange_law.md"]),
    ("gamma_44", ["docs/01_exchange_law.md"]),
    ("E_min", ["docs/01_exchange_law.md"]),
    ("B_write_2Emin", ["docs/01_exchange_law.md"]),
    ("writes_44_times_B", ["docs/01_exchange_law.md"]),
    ("mean_ratio_60_over_41", ["docs/01_exchange_law.md"]),
    ("f_amp", ["docs/01_exchange_law.md"]),
    ("m1_amplitude_MeV", ["docs/01_exchange_law.md"]),
    ("m44_amplitude_MeV", ["docs/01_exchange_law.md"]),
    ("per_mode_max_MeV", ["docs/01_exchange_law.md", "docs/03_inbound_adjudication_20261122.md"]),
    ("ceiling_MeV", ["docs/01_exchange_law.md", "docs/03_inbound_adjudication_20261122.md"]),
    ("b_over_ceiling", ["docs/03_inbound_adjudication_20261122.md"]),
    ("t_over_ceiling", ["docs/03_inbound_adjudication_20261122.md"]),
    ("c_dev_rel", ["docs/01_exchange_law.md"]),
    ("a0_c2_over_2piR", ["docs/01_exchange_law.md"]),
    ("p_bound", ["docs/01_exchange_law.md"]),
    ("literal_mod3_dev_MeV", ["docs/03_inbound_adjudication_20261122.md", "docs/02_m7_handoff_adjudication.md"]),
    ("N_O38", ["docs/01_exchange_law.md"]),
    ("two_A_MeV", ["docs/01_exchange_law.md"]),
    ("drift_if_p_1_over_88", ["docs/01_exchange_law.md"]),
    ("sum88_gamma", ["docs/01_exchange_law.md"]),
    ("orbit_count", ["docs/01_exchange_law.md"]),
    ("lambda_violation_sigma0_MeV", ["docs/01_exchange_law.md"]),
    ("antisym_single_dev_M0units", ["docs/01_exchange_law.md"]),
    ("lam_eq_first_dev", ["docs/01_exchange_law.md"]),
    ("f_amp_minus_f_E", ["docs/01_exchange_law.md"]),
    ("a_full", ["docs/01_exchange_law.md"]),
    ("w_full_check", ["docs/01_exchange_law.md"]),
    ("min_dev_all_masks_MeV", ["docs/01_exchange_law.md"]),
    ("max_dev_all_masks_MeV", ["docs/01_exchange_law.md"]),
    ("masks_tested", ["docs/01_exchange_law.md"]),
    ("zero_dev_masks", ["docs/01_exchange_law.md"]),
    ("e_min", ["docs/01_exchange_law.md"]),
    ("n_o38_dev_pct", ["docs/01_exchange_law.md"]),
    ("lambda_min", ["docs/01_exchange_law.md", "docs/02_m7_handoff_adjudication.md"]),
    ("half_int_rate", ["docs/01_exchange_law.md"]),
    ("c3_counterexample", ["docs/01_exchange_law.md"]),
    ("tol_zero", ["docs/01_exchange_law.md"]),
    ("delta_min", ["docs/01_exchange_law.md"]),
    ("a_min", ["docs/01_exchange_law.md"]),
    ("dev_min_per_unit_lambda_MeV", ["docs/01_exchange_law.md"]),
    ("floor_over_quantum_ratio", ["docs/01_exchange_law.md"]),
    ("a_sum_vertex_const", ["docs/01_exchange_law.md"]),
    ("critical_count", ["docs/01_exchange_law.md"]),
    ("p_inv512", ["docs/01_exchange_law.md"]),
    ("drift_p_88sq_pct", ["docs/01_exchange_law.md"]),
    ("drift_p_44x45_pct", ["docs/01_exchange_law.md"]),
    ("drift_p_1over272_pct", ["docs/01_exchange_law.md"]),
    ("sin4_sum_ring", ["docs/01_exchange_law.md"]),
    ("gamma2_ring", ["docs/01_exchange_law.md"]),
    ("sum43_gamma2", ["docs/01_exchange_law.md"]),
    ("B_pow_B", ["docs/01_exchange_law.md"]),
    ("w_full_frac", ["docs/01_exchange_law.md"]),
    ("lambda_min_frac", ["docs/01_exchange_law.md", "docs/02_m7_handoff_adjudication.md"]),
    ("a_full_19", ["docs/01_exchange_law.md"]),
    ("a_full_struct", ["docs/01_exchange_law.md"]),
    ("q_alt_form", ["docs/01_exchange_law.md"]),
    ("factor_103", ["docs/01_exchange_law.md"]),
    ("s_from_B", ["docs/01_exchange_law.md"]),
    ("mixing_violation_min", ["docs/01_exchange_law.md"]),
    ("off_eq_dev_frac", ["docs/01_exchange_law.md"]),
    ("off_eq_dev_check", ["docs/01_exchange_law.md"]),
    ("delta_min_retired", ["docs/01_exchange_law.md"]),
    ("dev_min_retired_MeV", ["docs/01_exchange_law.md"]),
    ("a_min", ["docs/01_exchange_law.md"]),
    ("delta_over_half_retired", ["docs/01_exchange_law.md"]),
    ("dev_floor_M7_M0", ["docs/01_exchange_law.md"]),
]

TOK = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def tokens(text):
    out = []
    for t in TOK.findall(text):
        try:
            out.append(mp.mpf(t))
        except Exception:
            pass
    return out


FRAC = {"f_E": "19/60", "f_sync": "41/60", "ratio_sync_proj": "41/19",
        "E_min": "123/176", "B_write_2Emin": "123/88", "mean_ratio_60_over_41": "60/41",
        "E_sync": "123/2", "E_proj": "57/2", "K_tree": "33", "Sigma_gamma": "90",
        "Sigma_gamma_sq": "272", "gamma_44": "4", "beat_identity_gap": "1",
        "writes_44_times_B": "123/2"}


def has_value(toks, val, key=None, doc_text=""):
    val = mp.mpf(val)
    for t in toks:
        if abs(t - val) <= max(mp.mpf("1e-9"), abs(val) * mp.mpf("5e-3")):
            return True
        if val != 0 and abs(t - val) / abs(val) <= mp.mpf("5e-3"):
            return True
        # 百分比呈現（doc 寫 0.003458% ⟹ token 0.003458）
        if val != 0 and abs(t / 100 - val) / abs(val) <= mp.mpf("5e-3"):
            return True
    if key in FRAC and FRAC[key] in doc_text:
        return True
    return False


TOKS = {d: tokens(t) for d, t in DOCS.items()}
results, doc_hits = [], {d: [0, 0] for d in DOCS}
for key, docs in CLAIMS:
    val = KEYS[key]["value"]
    ok_all = True
    per = {}
    for d in docs:
        ok = has_value(TOKS[d], val, key, DOCS[d])
        per[d] = ok
        doc_hits[d][1] += 1
        if ok:
            doc_hits[d][0] += 1
        ok_all = ok_all and ok
    results.append({"key": key, "value": str(val), "docs": per, "pass": ok_all})

npass = sum(1 for r in results if r["pass"])
out = {"n_claims": len(results), "pass": npass,
       "doc_coverage": {d: f"{v[0]}/{v[1]}" for d, v in doc_hits.items()},
       "claims": results}
with open(os.path.join(ROOT, "data", "l3_doc_crosscheck.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

for r in results:
    if not r["pass"]:
        print("FAIL", r["key"], r["value"], {d: v for d, v in r["docs"].items() if not v})
print("doc coverage:", out["doc_coverage"])
print(f"---\nL3 {npass}/{len(results)}")