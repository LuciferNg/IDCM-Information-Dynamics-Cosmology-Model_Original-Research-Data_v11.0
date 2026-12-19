#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/00 — R1 候選源清點（機械抄實，禁憑記憶轉述）
=========================================================

預註冊判據（跑前凍結；不得事後增減）
------------------------------------
P0  候選清單 = C1..C6，逐字凍結於本檔 `CANDS`。**不得增刪**（`01_problem_record §五 R1`）。
P1  每個候選至少 1 個源檔；每個源檔至少 1 條 verbatim 命中（子串必須在檔內**原樣**出現）。
P2  每個源檔記錄 sha256（provenance；日後上游改檔即失配 ⟹ 本輪引文失效，須重跑）。
P3  候選清單之 sha256 由本檔輸出並寫入 `data/00_inventory.json`；其後任何 session 加候選
    ⟹ 清單 sha 改變 ⟹ 判 FAIL（可機械偵測，不靠人工記憶）。
P4  任何 verbatim 命中缺失 ⟹ 該候選判 `NO-EVIDENCE`，計 FAIL；**不得以記憶補寫**。
P5  本 script 零數值推導：只讀、只抄、只核。所有物理判詞留給 scripts/01–05。

輸出
----
data/00_inventory.json  {candidates, frozen_sha256, per-source hits}
RESULT 行格式：`RESULT 00 R1  n_pass/n_total PASS  k_fail FAIL`
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
V11 = os.path.dirname(os.path.dirname(M34))          # .../IDCM-v11.0--Reality-Architecture
MP = os.path.join(V11, "main_problems")

CANDS = {
    "C1": {
        "title": "M12 CY₃ 投影 flavour index",
        "layer": "CY₃ 幾何／投影層",
        "sources": [
            ("m12_cy3_flavour_operator/docs/09_r3p1_kappa_blindness.md",
             ["該層冇 flavour index",
              "rank_ℚ(K^(1)) = 2",
              "x³⁴ (x² − 5)"]),
            ("m12_cy3_flavour_operator/docs/03_r2_method_gate.md",
             ["A₅ 頂點 × Z₂ 標籤",
              "0/900 可共存",
              "30 重 gauge"]),
            ("m12_cy3_flavour_operator/docs/10_r3p2_frustration_gauge.md",
             ["此路作廢"]),
        ],
    },
    "C2": {
        "title": "M15「3」之身份（A₅ d_fund／CY₃／B−1）",
        "layer": "群表示層（A₅ 度多重集）",
        "sources": [
            ("m15_cross_carrier_flavour/docs/25_a5_sixty_uniqueness.md",
             ["Σd(d−1)= 0 + 6 + 6 + 12 + 20 = 44",
              "d_fund = 3",
              "41 ∉"]),
            ("m15_cross_carrier_flavour/docs/06_cy3_verdict.md",
             ["|χ|/2 = **62**",
              "20.67 倍",
              "CROSS-IMPORT"]),
            ("m15_cross_carrier_flavour/docs/09_tenth_candidate_ngen_equals_B_minus_1.md",
             ["本判已被 `docs/10` 推翻"]),
        ],
    },
    "C3": {
        "title": "M20 第三因子（非遞移／非二部／±1 阻挫）",
        "layer": "鏈層算子（Φ ∉ Comm K）",
        "sources": [
            ("m20_third_factor_carrier/docs/01_phi_axiom_freeze.md",
             ["A2 非遞移    Φ ∉ Comm(K)",
              "A5 帶味",
              "= {2,3,4}"]),
            ("m20_third_factor_carrier/docs/02_r1r3_results.md",
             ["Φ = +L_(2,4)",
              "ρ_d = 85/41",
              "z = +47.6"]),
            ("m20_third_factor_carrier/docs/03_residual_register.md",
             ["f(K) = Comm(K)",
              "3606",
              "20,700"]),
        ],
    },
    "C4": {
        "title": "M14 §四十三 味對 Δ 軌道（43 vs 44）",
        "layer": "站／味對標籤層（Z_88×Z₂ 軌道）",
        "sources": [
            ("m14_uds_assignment/docs/49_final_push.md",
             ["946 價對 = C(44,2)",
              "軌道數 43",
              "基數不同 43 vs 44",
              "dof = 79,464",
              "1.4548"]),
        ],
    },
    "C5": {
        "title": "M24 L3 非等變 pushforward（語言工具，非源）",
        "layer": "語言層（測度傳輸）",
        "sources": [
            ("m24_structural_language_layer/docs/03_l3_measure_transport_result.md",
             ["命中 **0 / 6**",
              "塊數不同",
              "不存在"]),
            ("m24_structural_language_layer/docs/09_t3_dof_result.md",
             ["175 bits",
              "log₂ = 180.79"]),
        ],
    },
    "C6": {
        "title": "M21 N_d = 44 之群不變量（Σd(d−1)）",
        "layer": "群側計數不變量",
        "sources": [
            ("m21_algebra_generator/docs/01_a5_census_identity.md",
             ["解集 S = {(1, 3, 3, 4, 5)}",
              "= 44 = N_d",
              "249 種",
              "44 ∤ 60"]),
        ],
    },
}

PASS = 0
FAIL = 0
ROWS = []


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def frozen_sha():
    canon = json.dumps(CANDS, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(canon).hexdigest()


def main():
    print("== M34/00 R1 候選源清點（六候選凍結，verbatim 抄實）==")
    print(f"frozen candidate list sha256 = {frozen_sha()}")

    inv = {"frozen_sha256": frozen_sha(), "candidates": {}}

    # P0：候選數 = 6（凍結）
    chk("P0.1", len(CANDS) == 6, f"n_candidates={len(CANDS)}")

    for cid in sorted(CANDS):
        c = CANDS[cid]
        rec = {"title": c["title"], "layer": c["layer"], "sources": []}
        n_quotes = 0
        for rel, subs in c["sources"]:
            p = os.path.join(MP, rel)
            exists = os.path.isfile(p)
            chk(f"{cid}.exists:{rel}", exists, "" if exists else "MISSING FILE")
            if not exists:
                continue
            txt = open(p, encoding="utf-8").read()
            lines = txt.splitlines()
            srec = {"path": rel, "sha256": sha256_file(p), "quotes": []}
            for s in subs:
                idx = txt.find(s)
                ln = None
                if idx >= 0:
                    ln = txt.count("\n", 0, idx) + 1
                    n_quotes += 1
                    # 抄實：印出命中行全文（trim）
                    full = lines[ln - 1].strip()
                    print(f"  {cid} {rel}:{ln}  ⟶  {full[:160]}")
                srec["quotes"].append({"substr": s, "line": ln, "hit": idx >= 0})
                chk(f"{cid}.verbatim:{s[:28]}", idx >= 0,
                    f"{rel}:{ln}" if idx >= 0 else "NOT FOUND")
            rec["sources"].append(srec)
        chk(f"{cid}.P1", n_quotes >= 1, f"n_verbatim={n_quotes}")
        rec["n_verbatim"] = n_quotes
        inv["candidates"][cid] = rec

    out = os.path.join(M34, "data", "00_inventory.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    inv["checks"] = {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}
    json.dump(inv, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"wrote {out}")

    print(f"\nRESULT 00 R1  {PASS}/{PASS + FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
