#!/usr/bin/env python3
"""M64 共用小庫（純 stdlib；精確算術；零 import 上游腳本）"""
from fractions import Fraction
import json
from pathlib import Path


def _roots():
    here = Path(__file__).resolve().parent
    root = here.parent
    repo = root
    while not (repo / "main_problems").is_dir():
        if repo.parent == repo:
            raise RuntimeError("repo root not found")
        repo = repo.parent
    return root, repo, repo.parent / "IDCM-v10.0--It-From-Beat"


ROOT, REPO, V10 = _roots()
RES = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    RES.append({"tag": tag, "pass": ok, "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))
    return ok


def dump(name):
    d = {"script": name, "n_pass": sum(1 for r in RES if r["pass"]),
         "n_total": len(RES), "checks": RES}
    p = ROOT / "data" / (name + ".json")
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RESULT {d['n_pass']}/{d['n_total']} PASS")
    print("data:", p.relative_to(ROOT))
    return d["n_pass"], d["n_total"]


def text(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except OSError:
        return ""
