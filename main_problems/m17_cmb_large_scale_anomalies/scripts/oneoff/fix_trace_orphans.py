#!/usr/bin/python3
"""oneoff: 把 docs 內 UNTRACEABLE 數值改寫為 data 數字串之**前綴**（截斷，非四捨五入）

規則（idcm-eight-step-closeout ③）：doc 值必須係 data 字串之子串 ⟹ 位數 ≤ data 位數且逐字前段抄。
用法: python3 fix_trace_orphans.py [--apply]
"""
import glob
import os
import re
import sys
from pathlib import Path

REC = Path(__file__).resolve().parents[2]
TOK = re.compile(r"-?\d+\.\d{4,}")


def pool():
    s = []
    for pat in ("data/*.json", "data/*.log", "logs/*.txt"):
        for p in glob.glob(os.path.join(REC, pat)):
            s.append(Path(p).read_text(errors="ignore"))
    txt = "\n".join(s).replace("−", "-").replace(",", "")
    return set(re.findall(r"-?\d+\.\d+", txt))


def sig(t):
    return t.lstrip("-").replace(".", "").lstrip("0")


def best(token, poolnums):
    """找與 token 數值最接近之 data 數串，並回傳其前綴（長度 ≤ token 長度）"""
    try:
        v = float(token)
    except ValueError:
        return None
    cands = []
    for s in poolnums:
        try:
            x = float(s)
        except ValueError:
            continue
        if v == 0 and x != 0:
            continue
        rel = abs(x - v) / max(abs(v), 1e-30)
        if rel < 5e-3:
            cands.append((rel, s))
    if not cands:
        return None
    cands.sort()
    rel, s = cands[0]
    # 逐字前綴：由長到短找第一個 s.startswith(prefix) 且 prefix 至少 4 位有效數
    for L in range(len(token), 4, -1):
        pre = token[:L]
        if pre.endswith("."):
            continue
        if s.startswith(pre) and len(sig(pre)) >= 4:
            return pre
    # 若 token 係四捨五入，改用 s 之截斷前綴
    n_digits = len(token.lstrip("-").replace(".", ""))
    for L in range(len(s), 4, -1):
        pre = s[:L]
        if pre.endswith("."):
            continue
        if len(sig(pre)) == n_digits:
            return pre
    return None


def main():
    apply = "--apply" in sys.argv
    pn = pool()
    docs = sorted(glob.glob(os.path.join(REC, "docs", "*.md"))) + \
        [str(REC / f) for f in ("01_problem_record.md", "SESSION_START.md", "README.md",
                                "final_result.md")]
    mapping = {}
    for p in docs:
        txt = Path(p).read_text()
        for t in set(TOK.findall(txt.replace("−", "-"))):
            if t in pn or any(s.startswith(t) for s in pn):
                continue
            r = best(t, pn)
            if r and r != t:
                mapping[t] = r
    print(f"提案改寫 {len(mapping)} 個 token：")
    for k, v in sorted(mapping.items()):
        print(f"  {k} → {v}")
    if not apply:
        print("（dry-run；加 --apply 才落筆）")
        return 0
    # 單次 re.sub（禁逐 token .replace，會產生位移複本）
    pat = re.compile("|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True)))
    for p in docs:
        s = Path(p).read_text()
        new = pat.sub(lambda m: mapping[m.group(0)], s)
        if new != s:
            Path(p).write_text(new)
            print(f"改寫 {os.path.basename(p)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
