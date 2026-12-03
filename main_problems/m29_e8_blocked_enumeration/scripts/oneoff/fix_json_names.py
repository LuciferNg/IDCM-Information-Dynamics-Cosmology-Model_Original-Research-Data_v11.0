#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性：四件套之 json 清單補 .json 後綴（A3 認基名）。冪等；每處 assert 命中 1 次。"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assert ROOT.endswith("m29_e8_blocked_enumeration"), ROOT

OLD = ("json：00_reproduction_gate｜01_r1_small_case｜03_combine_runA｜03_combine_runA2｜\n"
       "      03_combine_runA_vs_runA2｜04_q3_tail_runA｜04_q3_tail_runA2｜04_q3_tail_ctrlonly｜\n"
       "      05_resume_gate｜06_audit_runA｜06_audit_runA2｜08_audit_verify")
NEW = ("json：00_reproduction_gate.json｜01_r1_small_case.json｜03_combine_runA.json｜\n"
       "      03_combine_runA2.json｜03_combine_runA_vs_runA2.json｜04_q3_tail_runA.json｜\n"
       "      04_q3_tail_runA2.json｜04_q3_tail_ctrlonly.json｜05_resume_gate.json｜\n"
       "      06_audit_runA.json｜06_audit_runA2.json｜08_audit_verify.json")

for f in ["README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md"]:
    p = os.path.join(ROOT, f)
    t = open(p, encoding="utf-8").read()
    n = t.count(OLD)
    if n == 0 and NEW in t:
        print(f"{f}: 已更新（冪等）")
        continue
    assert n == 1, f"{f} 命中 {n} 次"
    open(p, "w", encoding="utf-8").write(t.replace(OLD, NEW, 1))
    print(f"{f}: 已替換 1 次")