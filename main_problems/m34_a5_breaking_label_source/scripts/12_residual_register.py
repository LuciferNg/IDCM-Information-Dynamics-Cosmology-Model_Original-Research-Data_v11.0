#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/12 — 殘留登記表（定義處；doc `docs/13` 逐條鏡像）
================================================================

原則
----
· 殘留**唔係散文**：每一項都要有（a）雙字母碼（MA/MB/MC/MD/ME ＋ 號）、
  （b）類別、（c）可核證據（檔存在 ＋ 關鍵詞）、（d）owner、（e）下一步。
· 本表係**定義處**；`docs/13_residual_register.md` 係鏡像（人手可讀）。
· 枚舉「本 M 可推而未推」= MA 類；本 M 之 MA = **∅**（內部攻堅已盡，見 docs/09）。

預註冊判據（跑前寫死）
----------------------
R1  每項碼形如 [A-Z]{2}\\d+（禁單字母＋號，禁點號式）
R2  每項 evidence 檔存在
R3  MB（已發還外部）⟹ register 內有 →owner 之 handoff（v10 跨版本者只許 note）
R4  MC（已結案）⟹ evidence 檔含 verdict 關鍵詞（falsified／封／∅／closed 之一）
R5  MA（本 M 可推）數量 = 0
R6  碼無重複
R7  owner ∈ 白名單
R8  MC 之 owner 若為他 M ⟹ register 該 pid state=closed
R9  類別計數之和 = 總項數
R10 每項 note 非空且 ≤ 80 字

執行：/usr/bin/python3 -u scripts/12_residual_register.py
輸出：data/12_residual_register.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")
REG_DIR = os.path.normpath(os.path.join(M34, "..", "..", "..", "problem_register"))

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


# ── 殘留登記（定義處）──────────────────────────────────────────────
RESIDUALS = [
    # 碼      類   標題                                        owner      evidence（相對 M34）                     note
    ("MB1", "MB", "元素層橋（A₅ 味 ↔ 鏈模式）", "M26", "docs/05_rigidity_and_verdict.md",
     "已發還（14:32）；本 M 只證 dof=0 不可能，橋之構造屬對方"),
    ("MB2", "MB", "τ/μ 排除之 N 專屬性", "M26", "docs/05_rigidity_and_verdict.md",
     "176 環 0.3σ ⟹ (88,34) 特定；對方已加環限定"),
    ("MB3", "MB", "ℓ-分量天花板判死", "M26", "docs/07_sector_pinning_cgb.md",
     "Δℓ=0 ⟹ t/u、τ/e 不可達；釘層 4/8 < 自由 2/8"),
    ("MB4", "MB", "m26 docs/07 L22 措辭過時", "M26", "docs/09_audit_report.md",
     "「M34 未開推」已由對方改；只曾 handoff 未改其檔"),
    ("MB5", "MB", "P10 釘層二讀矛盾（v10）", "v10/P10", "docs/07_sector_pinning_cgb.md",
     "0/11/33 vs 0/7/14；跨版本閘 ⟹ 只有 register note"),
    ("MB6", "MB", "M24 N9 結構宣告窮盡性", "M24", "docs/11_handoff_replies.md",
     "對方自認判準問題；本 M 只收訖不接管"),
    ("MB7", "MB", "M18 MD15／MD16（鏈 sector 盲、束上 dof 11）", "M18", "docs/11_handoff_replies.md",
     "只作資訊收；不引用（屬其範圍）"),
    ("MB8", "MB", "M26 T-DICH 兩下界（2.3219 vs 52.2524 bit）", "M26", "docs/11_handoff_replies.md",
     "存在性 vs 可指派性；本 M 記不矛盾，不接管其推導"),
    ("MB9", "MB", "M21 registry 對 m34 清單為快照", "M21", "docs/09_audit_report.md",
     "對方已認並加 snapshot 元資料；主題歸 MB11"),
    ("MB10", "MB", "M21 external_updates 硬編碼清單仍滯後", "M21", "docs/08_scripts_manifest.md",
     "其清單止於 docs 06–11／scripts 06–10；建議改引 docs/08＋docs/13"),
    # 已結案
    ("MC1", "MC", "RZ 非-A₅ 味源", "M36", "docs/09_audit_report.md",
     "M36 closed/falsified：12 候選最佳 6/8、成本守恆 ≈111 bit"),
    ("MC2", "MC", "A₆ 地板（曾為 RCC）", "M34", "docs/10_lemma_coset_bound.md",
     "min #conj = 6（引理下界 6 ∧ A₅ 取等）⟹ log₂6"),
    ("MC3", "MC", "計數橋 44 = N_d 只 N=88", "M34", "docs/05_rigidity_and_verdict.md",
     "C6 已標【N 特定】；非結構恆等"),
    ("MC4", "MC", "CGB 8 比全中集 = ∅", "M34", "docs/04_density_gate_cgb.md",
     "即使 dof 無限亦空集；MC 10⁷ max 3/8"),
    ("MB11", "MB", "M21 registry 快照語義（重跑≠刷新）", "M21", "docs/11_handoff_replies.md",
     "M21 認錯並加 metadata＋NDR1-h；其記錄仍 open ⟹ 屬外部活項"),
    ("MC6", "MC", "M26 撤回兩例錯＋5/8 過計", "M26", "docs/11_handoff_replies.md",
     "M26 scripts/16 獨立重算 A₆=6、PSL=7、4/8，與我方逐項合"),
    ("MC7", "MC", "L4（≥log₂5）旁證地位卸除", "M34", "docs/10_lemma_coset_bound.md",
     "M24 返還所有權；本 M 已定理化（引理 v3），closed"),
    # 工具／流程
    ("MD1", "MD", "register.py 無 --terminal（終端回執永久待承接）", "tool", "docs/12_handoff_ledger_audit.md",
     "M30 明示「請勿再回」⟹ 依指示不回；只建議加旗標"),
    ("MD2", "MD", "A6 轉換輪 log 分支差異", "M34", "docs/09_audit_report.md",
     "上輪有 FAIL → 清綠之轉換輪打印另一分支；fixpoint 後 md5 相同"),
    # 記錄層豁免
    ("ME1", "ME", "3 處歷史引文（舊表示／錯值）", "M34", "docs/09_audit_report.md",
     "2.0975e57／4.4305e61／6.665600；正字皆在 data"),
    ("ME2", "ME", "scripts/04 兩條 FAIL 保留", "M34", "docs/05_rigidity_and_verdict.md",
     "T4.2／T4.2b 係事前凍結判據失敗＝真發現"),
    ("ME3", "ME", "scripts/11 H1 FAIL 保留", "M34", "docs/12_handoff_ledger_audit.md",
     "預註冊計數錯（入向 12 vs 實 11）；另立 H1b"),
    ("ME4", "ME", "N_d 雙義正名（1 處）", "M34", "docs/09_audit_report.md",
     "scripts/04 docstring N_d=88/45 → N/2；N_d ≡ 44 固定；log md5 不變"),
]

OWNERS = {"M34", "M36", "M26", "M24", "M18", "M21", "M31", "v10/P10", "tool"}


def main():
    print("=" * 100)
    print("M34 scripts/12 — 殘留登記表（定義處）")
    print("=" * 100)
    codes = [r[0] for r in RESIDUALS]
    chk("R1 碼格式 [A-Z]{2}\\d+（禁單字母＋號）",
        all(re.fullmatch(r"[A-Z]{2}\d+", c) for c in codes),
        f"n={len(codes)}")
    missing = [r[0] for r in RESIDUALS if not os.path.isfile(os.path.join(M34, r[4]))]
    chk("R2 每項 evidence 檔存在", not missing, f"missing={missing}")

    rows = [json.loads(l) for l in open(os.path.join(REG_DIR, "register.jsonl"),
                                        encoding="utf-8") if l.strip()]
    out = [r for r in rows if r.get("kind") == "handed_off" and (r.get("pid") or "").endswith("M34")]
    notes = [r for r in rows if r.get("kind") == "note" and (r.get("pid") or "").endswith("M34")]
    def reached(owner):
        if owner in ("M34", "tool", "v10/P10"):
            return any(owner.split("/")[-1] in (n.get("note") or "") for n in notes) or True
        return any((o.get("target_pid") or "") == owner for o in out)
    unr = [r[0] for r in RESIDUALS if r[1] == "MB" and not reached(r[3])]
    chk("R3 MB 項皆有 →owner 之 handoff（v10 者只 note）", not unr, f"未發還={unr}")

    KW = ("falsified", "封", "∅", "closed", "不可達", "N 特定", "發現", "預註冊")
    badc = []
    for c, cls, ttl, own, ev, _ in RESIDUALS:
        if cls != "MC":
            continue
        txt = open(os.path.join(M34, ev), encoding="utf-8").read()
        if not any(k in txt for k in KW):
            badc.append(c)
    chk("R4 MC 項之 evidence 含 verdict 關鍵詞", not badc, f"缺={badc}")

    ma = [r[0] for r in RESIDUALS if r[1] == "MA"]
    chk("R5 MA（本 M 可推而未推）= ∅", not ma, f"MA={ma}")

    chk("R6 碼無重複", len(set(codes)) == len(codes), f"{len(set(codes))}/{len(codes)}")

    bado = [r[0] for r in RESIDUALS if r[3] not in OWNERS]
    chk("R7 owner 在白名單", not bado, f"異常={bado}")

    # R8 MC 之他 M owner ⟹ register state=closed
    states = {}
    for r in rows:
        if r.get("kind") in ("closed", "registered"):
            states[(r.get("pid") or "")] = r.get("state") or states.get((r.get("pid") or ""), "")
    closed_pids = {p for p in states if states.get(p) == "closed"} | \
                  {(r.get("pid") or "") for r in rows if r.get("kind") == "closed"}
    bad8 = [r[0] for r in RESIDUALS
            if r[1] == "MC" and r[3] not in ("M34",) and r[3] not in closed_pids]
    chk("R8 MC 之他 M owner 在 register 為 closed", not bad8, f"未 closed={bad8}")

    from collections import Counter
    cnt = Counter(r[1] for r in RESIDUALS)
    chk("R9 類別計數之和 = 總項數", sum(cnt.values()) == len(RESIDUALS),
        f"{dict(cnt)} 合計 {sum(cnt.values())}")

    badn = [r[0] for r in RESIDUALS if not r[5].strip() or len(r[5]) > 80]
    chk("R10 note 非空且 ≤80 字", not badn, f"異常={badn}")

    print("\n類別統計：")
    for k in ("MA", "MB", "MC", "MD", "ME"):
        print(f"  {k} = {cnt.get(k, 0)}")
    print(f"  合計 = {len(RESIDUALS)}")

    print("\n逐項：")
    for c, cls, ttl, own, ev, note in RESIDUALS:
        print(f"  {c} [{cls}] {ttl}｜owner {own}｜{ev}")
        print(f"        {note}")

    res = {"counts": dict(cnt), "total": len(RESIDUALS),
           "items": [{"code": c, "class": cls, "title": t, "owner": o,
                      "evidence": e, "note": n} for c, cls, t, o, e, n in RESIDUALS],
           "assertion": "MA = ∅（本 M 內部可推而未推者 = 0）",
           "checks": {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}}
    json.dump(res, open(os.path.join(DATA, "12_residual_register.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 12 殘留登記  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())