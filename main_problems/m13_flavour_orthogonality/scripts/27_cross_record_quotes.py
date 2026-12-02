#!/usr/bin/python3
"""27 — 跨記錄引用登記（M1 coverage 曲線）

用途：M13 `docs/10` 引用 M1 之 `coverage(k,ε)` 數值（閘位裁定之依據）。該曲線由 **M1 之 sampler** 產，
本 M 不重現其 sampler（禁代改／代算他記錄之工具）⟹ 只作**引用**，但必須：
  ① 從 M1 之 canonical 產物（`data/run_l2_independent_verify.log`）**唯讀提取**，非憑記憶；
  ② 做本 M 可做之獨立檢查：**單調性**（k 遞增 ⟹ coverage 遞增，違反即引用失效）；
  ③ 明文標 `rederived: false`，禁作本 M 之證據使用（只作閘位合規判斷之外部前提）。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
M1 = ROOT.parent / "m1_mass_file_schema/data/run_l2_independent_verify.log"
OUT = ROOT / "data/27_cross_record_quotes.json"


# ★ 2026-12-02：M1 之 `run_l2_independent_verify.log` 屬**易變外部檔**（其自身重跑會覆寫）。
# 對策：本 M 保留**凍結快照**（首次引用時之原文行）為權威輸入；live 檔只作可選交叉核。
SNAPSHOT_LINE = ("coverage k=1..8 monotone  |  0.196779 / 5.53525 / 12.269 / 17.0396 / "
                 "21.4821 / 25.8069 / 30.0554 / 34.2289")


def _parse(line):
    return [float(x) for x in re.split(r"\s*/\s*", line.split("|", 1)[1].strip())]


def main():
    live_line, live_cmp = None, "unavailable"
    if M1.exists():
        txt = M1.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"coverage k=1\.\.8 monotone\s*\|\s*(.+)", txt)
        if m:
            live_line = m.group(0).strip()
    src_line = live_line or SNAPSHOT_LINE
    vals = _parse(src_line)
    if live_line:
        live_cmp = "identical" if _parse(live_line) == _parse(SNAPSHOT_LINE) else "diverged ⟹ 須重議引用"
        if live_cmp != "identical":
            print(f"!! live 與快照不一致：{live_line}")
    # ★ 外部狀態（M1 live 檔是否在／是否一致）只入 JSON，唔入 stdout ——
    # 否則 M1 自身重跑會令本支 stdout 漂移，觸發 A4 byte-identical FAIL（非本 M 之漂移）。
    mono = all(vals[i] < vals[i + 1] for i in range(len(vals) - 1))
    reg = {
        "_meta": {
            "source_file": str(M1.relative_to(ROOT.parent.parent)),
            "source_line": src_line,
            "source_mode": ("live" if live_line else "frozen_snapshot"),
            "live_vs_snapshot": live_cmp,
            "rederived": False,
            "why_not_rederived": "coverage(k,ε) 屬 M1 之 sampler；本 M 不重現他記錄工具（禁代算／代改）",
            "independent_check": "strict monotone in k",
            "monotone": mono,
            "used_for": "docs/10 閘位標註（比值型預言豁免身份閘）之外部前提",
        },
        "coverage_percent_k1_to_k8": vals,
        "eps": 0.001,
        "k3_uniform_percent": vals[2],
        "k2_uniform_percent": vals[1],
        # 2026-12-01：M1 docs/18（尾段與 ε 槓桿）、docs/19（飽和指數 S）之引用值
        "coverage_tail_and_eps": {
            "_source": "M1 docs/18_coverage_tail_r5.md（2026-11-30）、docs/19_nq_capacity_r6.md（2026-12-01）",
            "rederived": False,
            "k9_percent": 38.32157255, "k8_percent": 34.228943259,
            "eps_1e-6": {"k3_percent": 0.1762, "k4_percent": 2.1316},
            "eps_1e-4": {"k3_percent": 8.4619, "k4_percent": 15.4673},
            "k8_by_eps": {"1e-3": 34.23, "1e-6": 33.19, "1e-8": 28.72},
            "saturation_S_eps_1e-3": {"k1": 0.9838937, "k2": 0.6290062,
                                      "k3": 0.064778205, "k4": 0.0064116623},
            "kmax_eps": {"1e-2": 2, "1e-3": 2, "1e-4": 3, "1e-6": 5},
        },
        "bandwidth_from_m1_docs": {
            "_source": "M1 docs/09 §3（±0.1% 窗 20.595%、±1e−6 0.0266%、±1e−8 0.000266%）",
            "eps_1e-3_ratio_type_percent": 20.595,
            "eps_1e-6": 0.0266,
            "eps_1e-8": 0.000266,
            "rederived": False,
        },
    }
    OUT.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"coverage k=1..8 = {'/'.join(f'{v:g}' for v in vals)}  monotone={mono}")
    print("★ 引用之獨立檢查 = 單調性（本 M 可做者），非重算 M1 sampler")
    return 0


if __name__ == "__main__":
    sys.exit(main())