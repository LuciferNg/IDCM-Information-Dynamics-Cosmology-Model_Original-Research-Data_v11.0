#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN12：基準 v2（2026-12-31）—— 機械收項 ＋ 42 項新增分類

規則（v2 收項）：
  收項 = v10 rows 之 state ∈ {open, partial}  ∪  {state=registered ∧ verdict≠空}
  排除 = closed / merged / retracted（已閉、已併、已撤）

分類（新增 42 項）：
  24 regv：verdict=closed → A（帳務·state 滯後）；verdict=negative/falsified → X（已死）
  18 新活項：18 項逐一讀 final_result.md 首段（scripts/21_probe_v2.py 輸出）後人手判態；
           verdict=falsified → X（機械）；其餘按結論句判，置信 中／低 明標
"""
import json
import os
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# 第七輪（GN1）原文核後：v1 之 3 個 A2 改判 S，P15 U→H（存檔型）
V1_RECLASS = {
    "O17": ("S", "🟡 部分閉合：M_B 🟢 0.10%；Maser 經驗錨 🔴 撤回；Phillips α 65.5σ 排除／β 3.87σ，無替補"),
    "O129": ("S", "🟡 交回重驗完成：σ_sync=算子非 dip；dip 🔴 撤回；算子歸屬 O100/O133/O128（有主）"),
    "O141": ("S", "🟡 分析完成：7/11 數據源偏好；殘留 LRG1 −3.05σ、Lyα DH/rd +11.4σ"),
    "P15": ("H", "無 01_problem_record／final_result／結論句；13 docs 屬早期推導 atlas（存檔型）"),
}

NEW_LIVE_CLASS = {
    "O74": ("S", "中", "兩項目標一成一敗：ω_cmb 因子已推；θ*=θ_site×7/48 之分子 7=L₄ 仍屬 O73 輸入"),
    "O79": ("S", "中", "預言性分類已閉合；A1 待上游重算"),
    "O82": ("S", "中", "字典層✅/推導層🔴（12-19）；R5a-d 不可作證"),
    "O89": ("X", "高", "register verdict=falsified（開放）"),
    "O91": ("B", "低", "S8 幾何面閉合；σ₈ 絕對歸一化需恰好一個外部輸入（等同 A_s）"),
    "O172": ("S", "低", "v_SM 機制詮釋攻堅；殘餘全移交上游"),
    "O261": ("S", "中", "τ 天花板 0.01334/0.00238 vs 0.054；池缺口 1855×／193×"),
    "O263": ("S", "中", "傳播三算子已立；三主判詞負；κ 三分岔未定"),
    "O264": ("S", "中", "Γ_cond 無動力學來源（bounce/有限溫/主方程三封）；粒度 Γ_ℓ=4^−ℓ"),
    "O265": ("S", "低", "模態激發／衰減率（Fermi golden rule 離散版）；partial"),
    "O267": ("S", "中", "結構紅化 dβ/dℓ=88/21；動力學定義橋未推；觀測層混合 3.5σ 張力"),
    "P16": ("S", "低", "反應網絡與速率方程層（Γ_ab(T) 生成元）partial"),
    "P17": ("S", "中", "ℓ-傳輸核 L2 判負；K≡δ⟹缺口重定位 O83/A6＋O256"),
    "P18": ("S", "低", "凝聚與相變動力學（Γ_cond(ℓ) 事件率）partial"),
    "P19": ("S", "低", "場運動方程與缺陷動力學（EOM＋衰減率）partial"),
    "P20": ("S", "低", "結構形成與非線性演化（紅化／β 斜率機制）partial"),
    "O121/recurrence": ("S", "低", "44 模準週期譜容差 ε 最優復現時間（精確復現=∞ 已判）"),
    "O144/P4": ("S", "低", "連結層：強子譜多模複合＋跨尺度投影算子"),
}


def parse_status(version):
    r = subprocess.run(["/usr/bin/python3", "register.py", "status", "--version", version],
                       cwd=PR, capture_output=True, text=True)
    rows = {}
    for l in r.stdout.splitlines():
        import re
        m = re.match(r"^%s/(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)" % re.escape(version), l)
        if m:
            rows[m.group(1)] = {"state": m.group(2), "verdict": m.group(3),
                                "owner": m.group(5)}
    return rows


def main():
    st = json.load(open(os.path.join(ROOT, "data", "05_states.json"), encoding="utf-8"))
    v1 = {r["pid"]: r for r in st["mains"] + st["subs"]}
    v10 = parse_status("v10.0")

    # v1 中仍活（open/partial）者
    v1_live = {p: r for p, r in v1.items() if p in v10 and v10[p]["state"] in ("open", "partial")}
    v1_closed = sorted(p for p in v1 if p in v10 and v10[p]["state"] not in ("open", "partial"))

    from collections import Counter
    c_v1_live = Counter(r["態"] for r in v1_live.values())

    # 新增 42
    new_live = sorted(p for p in v10 if v10[p]["state"] in ("open", "partial") and p not in v1)
    regv = sorted(p for p in v10 if v10[p]["state"] == "registered"
                  and v10[p]["verdict"] not in ("-", ""))
    assert len(new_live) == 18 and len(regv) == 24, (len(new_live), len(regv))

    new_cls = {}
    for p, (k, conf, why) in NEW_LIVE_CLASS.items():
        assert p in new_live, p
        new_cls[p] = {"態": k, "置信": conf, "判據": why}

    regv_cls = {}
    for p in regv:
        v = v10[p]["verdict"]
        if v == "closed":
            regv_cls[p] = {"態": "A", "置信": "高", "判據": "verdict=closed 而 state=registered（帳務·滯後）"}
        else:
            regv_cls[p] = {"態": "X", "置信": "高", "判據": "verdict=%s（已死）" % v}

    tot = Counter(c_v1_live)
    # GN1 原文核後改判（v1 態 → 新態）
    for p, (k, why) in V1_RECLASS.items():
        tot[v1[p]["態"]] -= 1
        tot[k] += 1
        assert v1[p]["態"] != k
    for d in list(new_cls.values()) + list(regv_cls.values()):
        tot[d["態"]] += 1

    res = {
        "v1_total": 226, "v1_live": len(v1_live), "v1_closed": len(v1_closed),
        "v1_closed_pids": v1_closed,
        "v1_live_classes": dict(c_v1_live),
        "new_live_classes": {p: new_cls[p]["態"] for p in new_cls},
        "regv_classes": {p: regv_cls[p]["態"] for p in regv_cls},
        "v2_total": len(v1_live) + len(new_live) + len(regv),
        "v2_classes": {k: v for k, v in tot.items() if v},
    }
    json.dump(res, open(os.path.join(ROOT, "data", "21_baseline_v2.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)

    D16 = os.path.join(ROOT, "docs", "16_baseline_v2.md")
    with open(D16, "w", encoding="utf-8") as fh:
        fh.write("# M56 · 基準 v2（2026-12-31）—— 機械收項 ＋ 42 項新增分類\n\n")
        fh.write("> 由 `scripts/22_baseline_v2.py` 生成（CLI-only 讀 register；`scripts/21_probe_v2.py` "
                 "取 18 項 final_result 首段）。\n")
        fh.write("> v2 收項規則：`state ∈ {open, partial}` ∪ `{registered ∧ verdict≠空}`；"
                 "排除 closed/merged/retracted。\n\n")
        fh.write("## §1 由 v1 → v2\n\n```text\n")
        fh.write("v1 = 226（12-15）：現況仍 live %d／已 closed %d\n" % (len(v1_live), len(v1_closed)))
        fh.write("v1 live 類別：%s\n" % dict(c_v1_live))
        fh.write("新增 live（v1 未收）= %d；registered-with-verdict = %d\n" % (len(new_live), len(regv)))
        fh.write("v2 = %d ＋ %d ＋ %d = %d\n" % (len(v1_live), len(new_live), len(regv), res["v2_total"]))
        fh.write("v2 類別：%s\n```\n\n" % dict(tot))
        fh.write("## §2 v1 中已 closed 者（%d）\n\n```text\n%s\n```\n\n"
                 % (len(v1_closed), " ".join(v1_closed)))
        fh.write("## §3 新增 live 18 項（分類＝讀 final_result 首段；置信明標）\n\n")
        fh.write("| pid | 態 | 置信 | 判據 |\n|:--|:--|:--|:--|\n")
        for p in new_live:
            d = new_cls[p]
            fh.write("| `%s` | %s | %s | %s |\n" % (p, d["態"], d["置信"], d["判據"]))
        fh.write("\n## §3b GN1 原文核後改判（第七輪，docs/17 §1）\n\n")
        fh.write("| pid | 原態 | 新態 | 判據 |\n|:--|:--|:--|:--|\n")
        for p, (k, why) in V1_RECLASS.items():
            fh.write("| `%s` | %s | **%s** | %s |\n" % (p, v1[p]["態"], k, why))
        fh.write("\n## §4 registered-with-verdict 24 項（機械判）\n\n")
        fh.write("| pid | 態 | 判據 |\n|:--|:--|:--|\n")
        for p in regv:
            d = regv_cls[p]
            fh.write("| `%s` | %s | %s |\n" % (p, d["態"], d["判據"]))
        fh.write("\n## §5 邊界\n\n```text\n")
        fh.write("① v2 之 18 項分類係【首段讀】—— 未做 docs/10 級原文逐句覆核（置信 中/低）\n")
        fh.write("② v2 只重取收項與分類；DAG 已於 GN15 重算（docs/17 §4）；R／GL4 未重算（仍引 v1）\n")
        fh.write("③ v2 之 regv 24 項係 v1 規則盲點所致（state=registered 而已有 verdict）\n")
        fh.write("④ GN1 改判 4 項（docs/17 §1）：O17 O129 O141 A2→S；P15 U→H（存檔型）\n")
    print("v2 total=%d｜類別=%s" % (res["v2_total"], dict(tot)))
    print("v1 closed %d：%s" % (len(v1_closed), " ".join(v1_closed)))
    print("→ data/21_baseline_v2.json, docs/16_baseline_v2.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
