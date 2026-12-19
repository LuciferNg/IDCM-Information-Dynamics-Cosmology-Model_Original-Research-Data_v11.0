#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/32 — S30：第三類範式候選掃描（λ 三層 ／ Ω 三份額）

目的：問「是否需要第三張卡」—— 先掃有無倒置，再決定立卡。
判據（跑前寫死）：
  SWAP_λ：λ_C 配 1.4635…／0.03125；λ_B 配 2/123／0.03125；λ_P 配 2/123／1.4635…
  SWAP_Ω：Ω_b 配 16/60／4/15／41/60；Ω_DM 配 3/60／1/20／41/60；
          Ω_Λ 配 3/60／1/20／16/60／4/15
  排除：Ω_bh²／Ω_b h²（不同量）；否定語境行（作廢／誤／更正／讀作／已改／補正／陷阱／倒置／非）
  排除：範圍型（…／至／到）、複合式（值後接字母／運算符）
輸出：data/32_family3_scan.json ＋ run log
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"

LAM = {"C": ["2/123"], "B": ["1.46352549156242113615", "1.463525491", "1.46352549", "5/8", "(5+3\u221a5)/8"],
       "P": ["0.03125", "1/32"]}
OM = {"b": ["3/60", "1/20", "0.05"], "DM": ["16/60", "4/15"], "Λ": ["41/60"]}
OM_ALT = {"b": ["3/60", "1/20"], "DM": ["16/60", "4/15"], "Λ": ["41/60"]}

NEG = re.compile(r"作廢|作废|誤|误|更正|讀作|读作|已改|補正|陷阱|倒置|非結構|不計|撤回|已廢|禁")
UNIT = re.compile(r"(MeV|GeV|TeV|keV|eV|fm|Mpc|Gyr|K|%|s|Hz)$")
RANGE = re.compile(r"…|至|到|\.\.")
DECL = re.compile(r"≠\s*已註冊|非註冊|未註冊|不屬已註冊|不在註冊表")
SKIP_DIRS = {".git", "data", "_backup", "__pycache__", "node_modules"}
EXT = (".md", ".py", ".json", ".log")


def scan():
    hits = {"lambda": [], "omega": [], "declared": []}
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not f.endswith(EXT):
                continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 4 * 1024 * 1024:
                    continue
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            nfiles += 1
            rel = os.path.relpath(p, ROOT)
            # ★ SELF 排除（2026-12-04 修）：原無此守衛 ⟹ 本記錄 docs/14／15／17 之 λ／Ω 表
            #   被當成語料 ⟹ λ 1→3、Ω 0→3、verdict 由 NO_CARD_NEEDED 變 NEED_CARD（自餵）
            if rel.startswith("main_problems/m31_record_layer_audit/"):
                nfiles -= 1
                continue
            for i, ln in enumerate(txt.split("\n"), 1):
                if NEG.search(ln):
                    continue
                # ---- λ 三層 ----
                for m in re.finditer(r"λ[_]?\{?([CBP])[a-c]?\}?\s*(?:=|≡|≔)\s*([0-9./]+)", ln):
                    pre = ln[:m.start()].rstrip()
                    if pre[-1:] in "/×·*−" or pre[-1:].isdigit():
                        continue  # 1/λ_B、λ_B/λ_C 等：非賦值
                    tail = ln[m.end():]
                    if tail[:1] not in ("", " ", "\t", "，", ",", "。", "；", ";", "）", ")", "|", "｜", "、"):
                        continue  # 6√5／(φ⁴−1) 等：捕獲不完整
                    tag, val = m.group(1), m.group(2)
                    nxt = ln[m.end():m.end() + 1]
                    if UNIT.match(m.group(2)) or nxt.isalpha() or nxt in "+−-*/^":
                        continue
                    if RANGE.search(ln):
                        continue
                    ok_set = LAM.get(tag, [])
                    canon = any(val.startswith(v) for v in ok_set)
                    if not canon:
                        item = {"file": rel, "line": i, "tag": tag, "value": val,
                                "text": ln.strip()[:130]}
                        # ★ 自標非註冊者屬 collision 而非倒置（實錄 m28 docs/11:30「λ_B = 1/512 ≠ 已註冊」）
                        if DECL.search(ln):
                            hits["declared"].append(item)
                        else:
                            hits["lambda"].append(item)
                # ---- Ω 三份額 ----
                for m in re.finditer(r"Ω[_]?\{?(b|DM|Λ|m)\}?\s*(?:=|≈|∓|≠)\s*([0-9./]+)", ln):
                    tag, val = m.group(1), m.group(2)
                    if tag == "m":
                        continue
                    nxt = ln[m.end():m.end() + 1]
                    if nxt.isalpha() or nxt in "hH²^":
                        continue
                    if UNIT.match(m.group(2)) or RANGE.search(ln):
                        continue
                    if any(val.startswith(v) for v in OM_ALT.get(tag, [])):
                        continue
                    # 只當 val 屬「另一份額之正典值」才記倒置
                    others = {k: v for k, v in OM_ALT.items() if k != tag}
                    if any(val.startswith(v) for vs in others.values() for v in vs):
                        item = {"file": rel, "line": i, "tag": tag, "value": val,
                                "text": ln.strip()[:130]}
                        if DECL.search(ln):
                            hits["declared"].append(item)
                        else:
                            hits["omega"].append(item)
    return nfiles, hits


def main():
    nfiles, h = scan()
    print("=" * 84)
    print(f"M31 S30 — 第三類範式候選掃描｜掃 {nfiles} 檔（.md/.py/.json/.log，>4MB 跳過）")
    print("=" * 84)
    for k, label in (("lambda", "λ 三層（C／B／P）"), ("omega", "Ω 三份額（b／DM／Λ）")):
        print(f"\n[{label}] 倒置候選 {len(h[k])}")
        for x in h[k][:12]:
            print(f"  {x['file']}:{x['line']}  {x['tag']} = {x['value']}")
            print(f"      {x['text']}")
    if h["declared"]:
        print(f"\n[已自標非註冊 ⟹ collision，非倒置] {len(h['declared'])} 條")
        for x in h["declared"][:5]:
            print(f"  {x['file']}:{x['line']}  {x['tag']} = {x['value']}")
    verdict = "NEED_CARD" if (h["lambda"] or h["omega"]) else "NO_CARD_NEEDED"
    print(f"\n判：λ 未解 {len(h['lambda'])}／Ω 未解 {len(h['omega'])}／已自標 {len(h['declared'])} ⟹ {verdict}")
    json.dump({"files": nfiles, "hits": h, "verdict": verdict},
              open(os.path.join(HERE, "data", "32_family3_scan.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())