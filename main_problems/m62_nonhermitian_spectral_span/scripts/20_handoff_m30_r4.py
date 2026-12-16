"""scripts/20 — 向 M30 通報 R4（閉式 ＋ 缺口由 16.9286 → 14.2493 dex；同類容量上界 2.8949 → 6.3918）

冪等：已發過含 "R4" 之 M30 handoff 即 skip。
"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
M62 = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                   "IDCM-v11.0--Reality-Architecture", "main_problems", "m62_nonhermitian_spectral_span")
D10 = os.path.join(M62, "docs", "10_r3_capacity_withdrawal.md")

NOTE = (
    "R4 收口通報（缺口清單請以本條為準，取代 R1／R2 兩條）："
    "①【撤回】R1 之「非厄米 sup ≤ 1e5（5 dex）」係 240 組合外推，對整類 105 個結構象徵掃描即破；"
    "②凍結類（105 個結構象徵 × N ≤ 8100）之 sup = 2.464676e+06 = 6.3918 dex，並有【精確閉式】"
    "sup = coth²(γ/2) = 4·span(88)² − 2，tanh γ = sin²(π/88)（對勝者象徵 S6 精確，零掃描零擬合；L2 獨立重算差 1.3e−13）；"
    "★ 注意：此【非】普遍常數上界 —— 近零點型象徵之 min|a| 由網格距離控制，R 隨 N 多項式增長（C2／C3 已分列）；"
    "③故「這個凍結類之容量」= 6.3918 dex（唔係 3.7124，亦唔係已撤回之 5），"
    "與 M30 docs/22 所用之 M59 同類容量 2.8949 dex 屬不同量（前者含非正規複象徵族，後者為 span 遞歸）；"
    "④缺口：20.6411 − 6.3918 = 14.2493 dex（原報 16.9286 dex 作廢）；"
    "⑤死因由「容量唔够」改判【量化步距牆】：幾何族相鄰候選 ×1/r ≥ csc²(π/88) = 784.9647，命中窗只 ±0.1% ⟹ 差 3.9e5；"
    "k* = 68.568111／34.284055／10.615193 ∉ ℤ；⑥兩條負控制：非互易幾何（乘積恆 1）唔指數、局部弱耦合只給 ∝ε 分裂。"
    "⟹ 判詞 falsified 不變；M30「M₀ 須新算子類」之裁定不受影響（14.25 dex 仍 ≫ 任何同類容量）。"
)


def main():
    seen = False
    for line in open(os.path.join(REG, "register.jsonl")):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if (o.get("pid") == "M62" and o.get("kind") == "handed_off"
                and o.get("owner") == "M30" and "R4" in (o.get("note") or "")):
            seen = True
    print("[seen R4 handoff]", seen)
    if seen:
        return 0
    p = subprocess.run([sys.executable, "register.py", "handoff", "--pid", "M62",
                        "--target-pid", "M30", "--ref", D10, "--note", NOTE],
                       cwd=REG, capture_output=True, text=True)
    print(p.stdout.strip())
    if (p.stderr or "").strip():
        print("[stderr]", p.stderr.strip())
    print(f"[exit {p.returncode}]")
    return 0 if p.returncode == 0 else 1


sys.exit(main())
