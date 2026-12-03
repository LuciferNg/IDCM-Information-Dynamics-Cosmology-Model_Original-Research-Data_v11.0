#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — 文檔交叉核（通用模板；idcm-audit-verify §2.4；所有 M/O 記錄必跑）
================================================================================
用法
  1. 先跑 L2（`scripts/l2_independent_verify.py`）產出 `data/l2_independent_verify.json`
  2. `cp` 到 `<記錄>/scripts/l3_doc_crosscheck.py`，只改 `CLAIMS` 區塊
  3. `/usr/bin/python3 scripts/l3_doc_crosscheck.py`
     → `data/l3_doc_crosscheck.json` ＋ `data/run_l3.log`；FAIL>0 時 exit 1

鐵律
  R1 **唯讀**：本檔對任何 doc／script 只 open 讀，零寫入（只寫 data/ 下兩個輸出）。
  R2 期望值**只可來自 L2**（`_derived[key]`）；禁抄 docs 內數字（否則等於自我確認）。
  R3 比對用**數值容差依文檔有效位**：≥6 位 → 1e−4；≥4 位 → 5e−4；其餘 → 5e−3。
     禁「字串相等」式比對 —— 文檔必然用不同精度／記法（純小數 vs e-記法）。
  R4 **負值以絕對值比**：token 抽取唔保留正負號（文檔用 U+2212），若不取 abs，
     任何負期望值（dex、Δ、−log…）都會永遠 FAIL（M8 實錄）。
  R5 容差要**仍分辨得出真錯**：M8 實測 78.55 vs 79.5538 = 1.26% ⟹ 必須 FAIL；
     5.223686e35 vs 2.3e35 = 56% ⟹ 必須 FAIL。若某個 claim 用預設容差捉唔到，
     改 `tol=` 顯式收緊，**唔准**放寬吞數。
  R6 **細整數 claim 必須帶 `anchor`**：全 doc 掃數值時，`3`／`4`／`44`／`60` 這類小整數
     在 doc 任何處出現都會命中 ⟹ 零鑑別力（claim 形同裝飾）。帶 `anchor` 後只在該錨點
     ±span 字窗口抽數。落 claim 後必須做負控制：期望值 +1 必須 FAIL。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# 審計隔離時腳本會被複製到 work/ 根（非 work/scripts/）⟹ ROOT 必須自適應
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG = []
RES = {}
NFAIL = 0


# ============================================================================
# ① CLAIMS —— (doc, L2 key, 模式, 標籤)   ⚠️ 示例內容：換成本記錄嘅宣稱
#    模式："num"（數值容差，預設）｜"str"（L2 之 str 必須逐字出現）
#    可用 "tol": 顯式相對容差覆寫（更緊，用嚟捉二階換算錯）
#    ★ 細整數（3／4／44／60）：加 "anchor": "<錨點原文>"（可選 "span": 70）⟹ 只喺錨點
#       ±span 窗口抽數（R6）。唔加 ⟹ 全 doc 掃數，細整數 claim 零鑑別力。
# ============================================================================
CLAIMS = [
    {"doc": "docs/08_downstream_impact.md", "key": "cap", "label": "cap = 784.9646644"},
    {"doc": "docs/06_multiquantum.md", "key": "content_c_b", "label": "content_c_b = 74.907938919387"},
    {"doc": "docs/06_multiquantum.md", "key": "content_c_t", "label": "content_c_t = 89.639158306071"},
    {"doc": "docs/06_multiquantum.md", "key": "content_h_b", "label": "content_h_b = 30.184122161227"},
    {"doc": "docs/06_multiquantum.md", "key": "content_h_t", "label": "content_h_t = 24.898076881069"},
    {"doc": "docs/06_multiquantum.md", "key": "content_r_b", "label": "content_r_b = 59.815877838773"},
    {"doc": "docs/06_multiquantum.md", "key": "content_r_t", "label": "content_r_t = 65.101923118931"},
    {"doc": "docs/02_multiplicity.md", "key": "coverage_k1_pct", "label": "coverage_k1_pct = 0.1968"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k2_pct", "label": "coverage_k2 = 0.0554"},
    {"doc": "docs/02_multiplicity.md", "key": "coverage_k3_pct", "label": "coverage_k3_pct = 12.269"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k4_pct", "label": "coverage_k4_pct = 17.0396"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k5_pct", "label": "coverage_k5_pct = 21.4821"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k6_pct", "label": "coverage_k6_pct = 25.8069"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k7_pct", "label": "coverage_k7_pct = 30.0554"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "coverage_k8_pct", "label": "coverage_k8_pct = 34.2289"},
    {"doc": "docs/08_downstream_impact.md", "key": "coverage_log_m4_k4_pct", "label": "coverage_log_m4_k4_pct = 24.877"},
    {"doc": "docs/08_downstream_impact.md", "key": "coverage_log_pool_k4_pct", "label": "coverage_log_pool_k4_pct = 35.155"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "f1_cov_1e-3_pct", "label": "f1_cov_1e-3_pct = 20.595"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "f1_cov_1e-6", "label": "f1_cov_1e-6 = 0.000266"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "f1_cov_1e-8_pct", "label": "f1_cov_1e-8_pct = 0.000266"},
    {"doc": "docs/05_prereg_results.md", "key": "gamma_1", "label": "gamma_1 = 0.0050958"},
    {"doc": "docs/12_open_problems_inventory.md", "key": "lam_max_12", "label": "lam_max_12 = 45.5057"},
    {"doc": "docs/05_prereg_results.md", "key": "lam_max_2", "label": "lam_max_2 = 7.994904"},
    {"doc": "docs/02_multiplicity.md", "key": "lam_max_3", "label": "lam_max_3 = 11.97"},
    {"doc": "docs/08_downstream_impact.md", "key": "m0_ratio_v10", "label": "m0_ratio_v10 = 837.0860314"},
    {"doc": "docs/02_multiplicity.md", "key": "n_sums_k4", "label": "n_sums_k4 = 149986"},
    {"doc": "docs/02_multiplicity.md", "key": "rho_kmin_c", "label": "rho_kmin_c = 4285"},
    {"doc": "docs/02_multiplicity.md", "key": "rho_kmin_tau", "label": "rho_kmin_tau = 513"},
    {"doc": "docs/03_canonical_form.md", "key": "sigma44_d", "label": "sigma44_d = 0.04184450655"},
    {"doc": "docs/03_canonical_form.md", "key": "sigma44_e", "label": "sigma44_e = 0.004578693557"},
    {"doc": "docs/03_canonical_form.md", "key": "sigma44_u", "label": "sigma44_u = 0.01935420431"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_b_pct", "label": "singlemode_dev_b_pct = 97.33"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_c_pct", "label": "singlemode_dev_c_pct = 91.23"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_d_pct", "label": "singlemode_dev_d_pct = 7.98"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_e_pct", "label": "singlemode_dev_e_pct = 11.15"},
    {"doc": "docs/02_multiplicity.md", "key": "singlemode_dev_mu_pct", "label": "singlemode_dev_mu_pct = 0.83"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_s_pct", "label": "singlemode_dev_s_pct = 1.13"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_t_pct", "label": "singlemode_dev_t_pct = 99.94"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_tau_pct", "label": "singlemode_dev_tau_pct = 93.72"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "singlemode_dev_u_pct", "label": "singlemode_dev_u_pct = 4.65"},
    {"doc": "docs/03_canonical_form.md", "key": "t_b", "label": "t_b = 149.815877839"},
    {"doc": "docs/03_canonical_form.md", "key": "t_c", "label": "t_c = 45.6257446145"},
    {"doc": "docs/03_canonical_form.md", "key": "t_d", "label": "t_d = 0.167378026198"},
    {"doc": "docs/03_canonical_form.md", "key": "t_e", "label": "t_e = 0.018314774227"},
    {"doc": "docs/03_canonical_form.md", "key": "t_mu", "label": "t_mu = 3.78691442023"},
    {"doc": "docs/03_canonical_form.md", "key": "t_s", "label": "t_s = 3.34756052396"},
    {"doc": "docs/03_canonical_form.md", "key": "t_t", "label": "t_t = 6185.10192312"},
    {"doc": "docs/03_canonical_form.md", "key": "t_tau", "label": "t_tau = 63.6846508844"},
    {"doc": "docs/09_handoff_adjudication_r2.md", "key": "t_u", "label": "t_u = 0.0774168172564"},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def tokens(text):
    """抽全部數值 token → [(float, 有效位數)]（U+2212 先歸一）"""
    out = []
    text = re.sub(r"(?<=\d),(?=\d)", "", text)   # 千分位逗號歸一（149,986 → 149986）
    for m in TOK.finditer(text.replace("\u2212", "-")):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant) * (10.0 ** int(exp)) if exp else float(mant)
        except (ValueError, OverflowError):
            continue
        sig = len(mant.replace(".", "").lstrip("0")) or 1
        out.append((v, sig))
    return out


def match(toks, target, tol_override=None):
    """回傳 (命中?, 最近值, 相對差)；負期望值以絕對值比（R4）"""
    t = abs(target)
    best, best_d = None, float("inf")
    for v, sig in toks:
        if v == 0:
            continue
        rel = abs(abs(v) - t) / t if t != 0 else abs(abs(v) - t)
        tol = tol_override if tol_override else (1e-4 if sig >= 6 else (5e-4 if sig >= 4 else 5e-3))
        if rel <= tol and rel < best_d:
            best, best_d = v, rel
    return (best is not None), best, best_d


def window_around(text, anchor, span=70):
    """錨點窗口：去空白後 find(anchor)，回傳 anchor 前 12 字至後 span 字之子串（R6）。

    回傳 "" 表示錨點不存在 ⟹ 該 claim 必須 FAIL（唔可以靜靜退回全文掃）。
    """
    flat = re.sub(r"[\s\u00a0]+", "", text)
    a = re.sub(r"[\s\u00a0]+", "", str(anchor))
    i = flat.find(a)
    if i < 0:
        return ""
    return flat[max(0, i - 12): i + len(a) + span]


def main():
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH} —— 先跑 scripts/l2_independent_verify.py")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"keys = {sorted(der)[:8]}...")

    hdr("§1 逐 claim 交叉核（唯讀）")
    cache, by_doc = {}, {}
    for c in CLAIMS:
        doc, key, label = c["doc"], c["key"], c.get("label", c["key"])
        mode = c.get("mode", "num")
        p = ROOT / doc
        if not p.exists():
            chk(f"C.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        if key not in der:
            chk(f"C.{doc}.{label}（L2 key={key}）", False, "L2 冇此 key")
            continue
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1

        if mode == "str":
            want = der[key]["str"]
            ok = want in cache[doc]
            if ok:
                by_doc[doc][0] += 1
            chk(f"C.{doc.split('/')[-1][:16]}.{label}（字串）", ok,
                f"L2 = {want!r}" if ok else f"✗ 文檔冇 {want!r}")
            continue

        exp = der[key].get("float")
        if exp is None:
            chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, "L2 值超出 float 範圍（改用 str 模式）")
            continue
        _txt = cache[doc]
        if c.get("anchor"):
            _txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not _txt:
                chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, f"✗ 錨點「{c['anchor']}」不存在")
                continue
        ok, got, rel = match(tokens(_txt), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:16]}.{label}", ok,
            f"L2 {exp:.6g} ↔ 文檔 {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，文檔最近 {got if got is None else format(got, '.6g')}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in by_doc.items():
        print(f"    {d:46s} {h}/{t}")
        chk(f"F.{d} 全命中（{h}/{t}）", h == t)

    hdr("§3 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    _pas = n - NFAIL
    print(f"{_pas}/{n} PASS（L3）")     # A6 類檢查之讀取格式
    LOG.append(f"{_pas}/{n} PASS（L3）")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc}
    RES["pass"] = n - NFAIL
    RES["fail"] = NFAIL

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
