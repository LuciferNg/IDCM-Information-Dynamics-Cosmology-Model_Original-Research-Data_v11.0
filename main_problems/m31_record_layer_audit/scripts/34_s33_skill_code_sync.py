#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/34 — S33：skill ↔ 程式碼同步閘（S33）

病：skill 寫「requires_cue 已生效／守衛 ⑨⑩⑪⑫ 齊全」而程式碼未接線 ⟹ 下次照 skill 做會用壞尺
法：把 skill 之【可機檢主張】逐條對照程式碼／資料實况；任一不符即 FAIL

斷言（8）：
  K1 scripts/21 有 requires_cue 自檢 A6
  K2 data/21_symbol_domain.json：n == 20 且 selfcheck_pass
  K3 scripts/22 有 requires_cue 門檻（alt 須命中 cue）
  K4 scripts/22 NEGCTX 含 崩 與 不可達
  K5 scripts/22 守衛③ 含除號 ÷ 且【跳空白】判定（pre_s rstrip）
  K6 scripts/22 有 collision_values 分支（碰撞 ≠ 缺陷）
  K7 scripts/22 有守衛⑨ 比值表 及 ⑩ ％守衛 及 ⑦ 元組 及 ⑧ 範圍
  K8 skill 檔含四個關鍵詞：requires_cue／入冊 ≠ 生效／unknown 四路分流／requires_cue 收緊後回升
輸出：data/34_skill_code_sync.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S21 = os.path.join(HERE, "scripts", "21_s19_symbol_registry.py")
S22 = os.path.join(HERE, "scripts", "22_s20_registry_check.py")
REG = os.path.join(HERE, "data", "21_symbol_domain.json")
SKILL = "/home/wsl/.hermes/skills/idcm/idcm-record-layer-scans/SKILL.md"
OUT = os.path.join(HERE, "data", "34_skill_code_sync.json")


def main():
    t21 = open(S21, encoding="utf-8").read()
    t22 = open(S22, encoding="utf-8").read()
    reg = json.load(open(REG, encoding="utf-8"))
    sk = open(SKILL, encoding="utf-8").read() if os.path.exists(SKILL) else ""

    checks = {
        "K1_21_has_A6": ("a6" in t21 and "requires_cue" in t21),
        "K2_registry_20_and_pass": (reg.get("n") == 20 and bool(reg.get("selfcheck_pass"))),
        "K3_22_gates_requires_cue": ("requires_cue" in t22 and 're.search(a["requires_cue"], ln)' in t22),
        "K4_22_negctx_has_beng": ("崩" in t22 and "不可達" in t22),
        "K5_22_guard3_skips_space": ("÷" in t22 and "pre_s[-1:]" in t22),
        "K6_22_collision_branch": ("collision_values" in t22 and '"collision"' in t22),
        "K7_22_guards_7_8_9_10": all(s in t22 for s in ("\\s*,\\s*-?\\d", "至|到", r"\.\.", "[:：]\\s*Ω", "%％")),
        "K8_skill_has_four_keys": all(k in sk for k in ("requires_cue", "入冊 ≠ 生效",
                                                       "unknown 四路分流", "收緊後 open 數會【回升】")),
    }
    ok = all(checks.values())
    print("=" * 80)
    print(f"M31 S33 — skill ↔ 程式碼同步閘｜skill {len(sk)} 字元｜註冊表 {reg.get('n')} 符號")
    print("=" * 80)
    for k, v in checks.items():
        print(f"  [{'PASS' if v else 'FAIL'}] {k}")
    json.dump({"checks": checks, "all_pass": ok,
               "skill_bytes": len(sk), "n_symbols": reg.get("n")},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())