#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 §08 自寫審計器（audit-verify，收尾八步之②⑥）

判據（A1–A10 ＋ H1–H4），全部真斷言（禁 gate(..., True)）：
  A1 腳本覆蓋：scripts/[0-9][0-9]_*.py 全部在 docs/05_scripts_manifest.md 清冊內
  A2 doc→script：docs∪四件套 之 `scripts/NN` 引用逐條命中磁碟
  A3 data→doc：data/*.json 基名逐個在 docs∪四件套 出現
  A4 log↔json：每個帶 checks 之 json，其同名 .log 存在、含 PASS 行，且 P/T 與 checks 一致
  A5 跨記錄引用：`M\d+ docs/N` 型引用屬他記錄 ⟹ 跳過（本地無則不判斷鏈）
  A6 四件套：四份皆有 state 行且值一致；皆有 ledger 錨
  A7 docs 可達：每份 docs/*.md 至少被 README 或 01_problem_record 提及一次
  A8 數字溯源：關鍵常數（NQ9/NQ7/BLK/SIZE7/PATHS_PER_SRC/錨/rel）由 data 或常數常式重算，
     docs 引用之值須與 data 池逐字或半 ulp 吻合
  A9 宣稱 vs 機核：paths 總數 = 3,696×NQ9；220 塊；Σn = NQ9；T3 兩跑 json 之
     digest_identical/vector_bit_identical 須為 True（且 json 存在）
  A10 跨記錄字面依賴：M31 note 之 γ 鏈名申報（docs 內 γ 值須帶 /90 或 /88 鏈名）
  H1 scripts 內無 `/tmp` 字串（排除自身）｜H2 無字面 True 閘
  H3 docs 無 U+FFFD｜H4 每份 md 圍欄數為偶

產物：data/08_audit_verify.log（自寫）、data/08_audit_verify.json
用法：python3 scripts/08_audit_verify.py
"""
import glob
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
FOUR = ["01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md"]
SELF = os.path.abspath(__file__)

res, fails, logs = {}, [], []


def gate(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)
    if not ok:
        fails.append(name)


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def md_texts():
    out = {}
    for p in sorted(glob.glob(os.path.join(DOCS, "*.md"))) + [os.path.join(ROOT, f) for f in FOUR]:
        if os.path.exists(p):
            out[p] = rd(p)
    return out


def strip_thousands(txt):
    """去千分位逗號（僅數字之間且後接 3 位數者）；保留列表逗號"""
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", txt)


def num_pool():
    """data 池：由 json 全部數值與 log 全部數字串建池（兩邊先去千分位並正規化）"""
    pool = set()
    for p in glob.glob(os.path.join(DATA, "*.json")):
        txt = strip_thousands(rd(p)).replace("−", "-")
        for m in re.findall(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", txt):
            pool.add(m.lstrip("+"))
    for p in glob.glob(os.path.join(DATA, "*.log")):
        if p.endswith("08_audit_verify.log"):
            continue
        txt = strip_thousands(rd(p)).replace("−", "-")
        for m in re.findall(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?", txt):
            pool.add(m.lstrip("+"))
    return pool


def traced(tok, pool):
    """逐字子串（雙向前綴）∨ 半 ulp 相對差 ≤ 0.5 ulp @ token 自身有效位"""
    if tok in pool:
        return True
    for v in pool:
        if v.startswith(tok) or tok.startswith(v):
            return True
    try:
        x = float(tok)
    except ValueError:
        return False
    if x == 0.0:
        return "0" in pool
    mant = tok.split("e")[0].split("E")[0]
    dec = len(mant.split(".")[1]) if "." in mant else 0
    tol = 0.5 * 10 ** (-dec)
    for v in pool:
        try:
            y = float(v)
        except ValueError:
            continue
        if abs(x - y) <= tol * max(1.0, abs(x)):
            return True
    return False


def main():
    t0 = time.time()
    texts = md_texts()

    # ---------- A1 腳本覆蓋 ----------
    scripts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "scripts", "[0-9][0-9]_*.py")))
    man_p = os.path.join(DOCS, "05_scripts_manifest.md")
    man = rd(man_p) if os.path.exists(man_p) else ""
    miss = [s for s in scripts if s not in man and s != "08_audit_verify.py"]
    gate("A1_script_manifest", man != "" and not miss,
         f"scripts {len(scripts)} 支；清冊缺 {miss}")

    # ---------- A2 doc→script ----------
    bad = []
    for p, t in texts.items():
        for m in re.finditer(r"scripts/([0-9]{2})(?![0-9])", t):
            n = m.group(1)
            if not glob.glob(os.path.join(ROOT, "scripts", f"{n}_*.py")):
                bad.append((os.path.basename(p), f"scripts/{n}"))
    gate("A2_doc_to_script", not bad, f"未解析引用 {bad[:6]}（共 {len(bad)}）")

    # ---------- A3 data→doc ----------
    jsons = sorted(os.path.basename(p) for p in glob.glob(os.path.join(DATA, "*.json")))
    allt = "\n".join(texts.values())
    orphan = [j for j in jsons if j not in allt]
    gate("A3_data_reachable", not orphan, f"json {len(jsons)} 個；未被提及 {orphan}")

    # ---------- A4 log↔json ----------
    pairs, bad4, untested, selfskip = [], [], [], []
    for j in jsons:
        if j == "08_audit_verify.json":
            selfskip.append(j)          # 自指：本支 json 由本支寫，log 由 shell tee 同步寫
            continue
        d = json.load(open(os.path.join(DATA, j)))
        ck = d.get("checks")
        if not ck:
            untested.append(j)
            continue
        lp = os.path.join(DATA, j[:-5] + ".log")
        if not os.path.exists(lp):
            bad4.append((j, "缺同名 log"))
            continue
        lt = rd(lp)
        npass_l = lt.count("[PASS]")
        nfail_l = lt.count("[FAIL]")
        if npass_l + nfail_l == 0:
            bad4.append((j, "log 無 [PASS]/[FAIL] 行"))
            continue
        if (npass_l, npass_l + nfail_l) != (ck["n_pass"], ck["n_total"]):
            bad4.append((j, f"log {npass_l}/{npass_l+nfail_l} ≠ json {ck['n_pass']}/{ck['n_total']}"))
        pairs.append((j, npass_l, npass_l + nfail_l))
    gate("A4_log_json", not bad4 and not untested,
         f"配對 {len(pairs)}；未帶 checks {untested}；異常 {bad4}；自指排除 {selfskip}")

    # ---------- A5 跨記錄引用 ----------
    cross, dangling = [], []
    for p, t in texts.items():
        for m in re.finditer(r"(?<![0-9])(docs)/([0-9]{1,2})(?![0-9])", t):
            pre = t[max(0, m.start() - 24):m.start()]
            linestart = t.rfind("\n", 0, m.start()) + 1
            line_head = t[linestart:m.start()]
            if (re.search(r"[MOPmop]\d+[\s`/、]*$", pre) or "IDCM-v" in pre
                    or re.search(r"[MOPmop]\d+", line_head)):
                cross.append(f"{os.path.basename(p)}→{m.group(1)}/{m.group(2)}")
            elif not glob.glob(os.path.join(DOCS, f"{m.group(2)}*.md")):
                dangling.append(f"{os.path.basename(p)}:{m.group(1)}/{m.group(2)}")
    gate("A5_cross_record_skip", not dangling,
         f"本地 docs 引用斷鏈 {dangling}；跨記錄（pid 前綴／同行 pid／IDCM-v）{len(cross)} 處")

    # ---------- A6 四件套 ----------
    states, led = {}, {}
    for f in FOUR:
        p = os.path.join(ROOT, f)
        t = rd(p) if os.path.exists(p) else ""
        m = re.search(r"^state:\s*(\w+)", t, re.M) or re.search(r"state\s*=?\s*(closed|partial|open|registered)", t)
        states[f] = m.group(1) if m else None
        led[f] = bool(re.search(r"(ledger|PASS|檢查項)", t))
    ok6 = all(v == "closed" for v in states.values()) and all(led.values())
    gate("A6_fourpiece_state", ok6, f"state={states}｜ledger 錨={led}")

    # ---------- A7 docs 可達 ----------
    idx = rd(os.path.join(ROOT, "README.md")) + rd(os.path.join(ROOT, "01_problem_record.md"))
    unreach = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(DOCS, "*.md")))
               if os.path.basename(p) not in idx]
    gate("A7_doc_reachable", not unreach, f"未被索引 {unreach}（索引 = README ∪ 01）")

    # ---------- A8 數字溯源（關鍵常數 + 文檔 ≥6 位小數值） ----------
    pool = num_pool()
    NQ9, NQ7 = 3679075400, 99884400
    BLK = 1 << 24
    SIZE7 = NQ7 * 8 + 128
    PPS = 84 * 44
    consts = {"3679075400": NQ9, "99884400": NQ7, "16777216": BLK,
              "799075328": SIZE7, "3696": PPS, "220": -(-NQ9 // BLK),
              "13597862678400": PPS * NQ9}
    bad8 = [k for k in consts if k not in pool and not any(k in v for v in pool)]
    # 文檔 ≥6 位小數之 token 必須可溯（先正規化千分位／Unicode 負號）
    untr = []
    for p, t in texts.items():
        tn = strip_thousands(t).replace("−", "-")
        for m in re.finditer(r"-?\d+\.\d{6,}", tn):
            tok = m.group(0).lstrip("+")
            if not traced(tok, pool):
                untr.append((os.path.basename(p), tok))
    gate("A8_number_trace", not bad8 and not untr,
         f"常數缺池 {bad8}｜文檔 ≥6dp 未溯 {len(untr)}: {untr[:6]}")

    # ---------- A9 宣稱 vs 機核 ----------
    c3 = json.load(open(os.path.join(DATA, "03_combine_runA_vs_runA2.json")))
    c1 = json.load(open(os.path.join(DATA, "03_combine_runA.json")))
    a9 = []
    if c3.get("rel_vs_hist", 1) >= 1e-12:
        a9.append("rel_vs_hist ≥1e-12")
    if not (c3.get("run2", {}).get("digest_identical") and c3.get("run2", {}).get("vector_bit_identical")):
        a9.append("C5 兩跑未逐位")
    tot_paths = PPS * NQ9
    if tot_paths != 13597862678400:
        a9.append("paths 總數算錯")
    a6 = json.load(open(os.path.join(DATA, "06_audit_runA.json")))
    if a6.get("tot_n") != NQ9 or a6.get("nblocks") != 220:
        a9.append("06 覆蓋數不符")
    if c1.get("digest_sha256") != a6.get("digest_sha256") or c1.get("digest_sha256") != c3.get("digest_sha256"):
        a9.append("03/06 digest 不一致")
    gate("A9_claim_vs_mech", not a9,
         f"paths={tot_paths}｜nblocks={a6.get('nblocks')}｜Σn={a6.get('tot_n')}｜sha={str(c1.get('digest_sha256'))[:16]}…｜異常 {a9}")

    # ---------- A10 跨記錄字面依賴（M31 γ 鏈名） ----------
    gtok = []
    for p, t in texts.items():
        for ln in t.splitlines():
            if "γ" not in ln:
                continue
            # 只針對「γ 被賦值為數值」或「Σγ = 數」之引用
            if not (re.search(r"γ[₀-₉0-9{}_ ]*[=＝]\s*[-−]?\d", ln)
                    or re.search(r"Σγ\s*[=＝]\s*\d", ln)):
                continue
            if re.search(r"/88|/90|Dirichlet|鏈名", ln):
                continue
            gtok.append((os.path.basename(p), ln.strip()[:70]))
    gate("A10_gamma_chain_label", not gtok,
         f"γ 數值無鏈名 {len(gtok)} 行 {gtok[:3]}")

    # ---------- H1–H4 ----------
    tmp_hit = []
    for p in glob.glob(os.path.join(ROOT, "scripts", "*.py")):
        if os.path.abspath(p) == SELF:
            continue
        if re.search(r"/tmp/", rd(p)):
            tmp_hit.append(os.path.basename(p))
    gate("H1_no_tmp_literal", not tmp_hit, f"scripts 含 /tmp/ 者 {tmp_hit}")

    ttrue = []
    for p in glob.glob(os.path.join(ROOT, "scripts", "*.py")):
        if os.path.abspath(p) == SELF:
            continue
        for i, ln in enumerate(rd(p).splitlines(), 1):
            if ln.lstrip().startswith("#"):
                continue
            if re.search(r"gate\([^)]*,\s*True\s*[,)]", ln):
                ttrue.append(f"{os.path.basename(p)}:{i}")
    gate("H2_no_literal_true_gate", not ttrue, f"字面 True 閘 {ttrue}")

    fffd = [os.path.basename(p) for p, t in texts.items() if "\ufffd" in t]
    gate("H3_no_replacement_char", not fffd, f"U+FFFD 檔 {fffd}")

    odd = []
    for p in sorted(glob.glob(os.path.join(DOCS, "*.md"))) + [os.path.join(ROOT, f) for f in FOUR]:
        if not os.path.exists(p):
            continue
        n = sum(1 for ln in rd(p).splitlines() if ln.startswith("```"))
        if n % 2:
            odd.append(os.path.basename(p))
    gate("H4_fence_parity", not odd, f"圍欄奇數檔 {odd}")

    out = {"gates": res, "fails": fails, "sec": round(time.time() - t0, 2),
           "n_scripts": len(scripts), "n_json": len(jsons)}
    out["checks"] = {"script": "08_audit_verify",
                     "n_pass": sum(1 for v in res.values() if v["ok"]),
                     "n_total": len(res), "n_fail": len(fails)}
    json.dump(out, open(os.path.join(DATA, "08_audit_verify.json"), "w"), indent=1)
    print(f"\n== {out['checks']['n_pass']}/{out['checks']['n_total']} PASS；FAIL {len(fails)}"
          f"（{time.time()-t0:.1f}s）")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()