#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/01 — 路線抄實（T1：逐條對出處，禁憑記憶）

做法：**直接讀來源檔**，以 regex 抓行，斷言關鍵字串存在；再把「兩活路線」
      （M14 docs/55 §七）與生效六路（SESSION_START §6.4）逐條落到 JSON。
      本腳本不引入任何新數值。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))          # IDCM-v11.0 repo
V10 = os.path.join(os.path.dirname(V11), "IDCM-v10.0--It-From-Beat")

SRC = {
    "m14_55": os.path.join(V11, "main_problems/m14_uds_assignment/docs/55_m0_scale_attack.md"),
    "m14_57": os.path.join(V11, "main_problems/m14_uds_assignment/docs/57_residual_and_physics_application.md"),
    "m8_fr":  os.path.join(V11, "main_problems/m8_m0_fan_rederivation/final_result.md"),
    "m25_fr": os.path.join(V11, "main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md"),
    "m26_fr": os.path.join(V11, "main_problems/m26_product_spectrum_mass_carrier/final_result.md"),
    "start":  os.path.join(ROOT, "SESSION_START.md"),
    "o51":    os.path.join(V10, "open_problems_fresh/o51_kchain_origin/01_problem_record.md"),
    "o86":    os.path.join(V10, "open_problems_fresh/o86_sm_gr_coupling/docs/04_open_problem_closure.md"),
}

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def grab(key, pattern, maxlines=3):
    """回傳 (行號, 行內容) 清單；檔案不存在 ⟹ 拋錯。"""
    path = SRC[key]
    out = []
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            if re.search(pattern, line):
                out.append((i, line.rstrip("\n")))
                if len(out) >= maxlines:
                    break
    return out


# ── 1. 「兩活路線」原文（M14 docs/55 §七）──────────────────────────
r_i = grab("m14_55", r"^\s*\(i\)\s*樣本外預言路線")
r_ii = grab("m14_55", r"^\s*\(ii\)\s*K_tree 分形遞歸")
chk("1.1 docs/55 §七 路線 (i) 樣本外預言", len(r_i) == 1, f"L{r_i[0][0]}: {r_i[0][1].strip()[:60]}" if r_i else "NOT FOUND")
chk("1.2 docs/55 §七 路線 (ii) K_tree 分形遞歸/MERA", len(r_ii) == 1,
    f"L{r_ii[0][0]}: {r_ii[0][1].strip()[:60]}" if r_ii else "NOT FOUND")
tail = grab("m14_55", r"γ_n\(88\) = γ̃_\{2n\}\(176\)|γ_n\(88\) = γ", maxlines=2)
chk("1.3 docs/55 §七 (ii) 之分形恆等式條文", len(tail) >= 1, f"L{tail[0][0]}" if tail else "NOT FOUND")

# 5σ 上限句（(i) 之判別力根據）
cap = grab("m14_55", r"σ 上限 ~2\.4σ|永遠到唔到 5σ", maxlines=1)
chk("1.4 docs/55 §七 (i) 之 5σ 判別力句", len(cap) == 1, f"L{cap[0][0]}" if cap else "NOT FOUND")

# ── 2. M14 docs/57 §十三：路線 Ⅴ 與 N1/N2 ─────────────────────────
r5 = grab("m14_57", r"路線 Ⅴ M₀ 標度")
n1 = grab("m14_57", r"^N1\s+M₀ 六路之 D")
n2 = grab("m14_57", r"^N2\s+M₀ 六路之 C")
chk("2.1 docs/57 §13.3 路線 Ⅴ → M30", len(r5) == 1, f"L{r5[0][0]}" if r5 else "NOT FOUND")
chk("2.2 docs/57 §13.4 N1 = 六路 D（時間錨）", len(n1) == 1, f"L{n1[0][0]}" if n1 else "NOT FOUND")
chk("2.3 docs/57 §13.4 N2 = 六路 C（V_Λ↔M₀）", len(n2) == 1, f"L{n2[0][0]}" if n2 else "NOT FOUND")

# ── 3. M8 final_result 未閉合項（路線歸屬）────────────────────────
m8a = grab("m8_fr", r"μ = M₀/M_Pl 之結構")
m8b = grab("m8_fr", r"X₀ = M₀/E_kchain")
m8c = grab("m8_fr", r"N_IDCM = 7\.8846e60")
chk("3.1 M8 未閉合 1：μ=M₀/M_Pl（需新算子）", len(m8a) == 1, f"L{m8a[0][0]}" if m8a else "NOT FOUND")
chk("3.2 M8 未閉合 2：X₀ 等價形式", len(m8b) == 1, f"L{m8b[0][0]}" if m8b else "NOT FOUND")
chk("3.3 M8 未閉合 3：N_IDCM 屬 O212（不重推）", len(m8c) == 1, f"L{m8c[0][0]}" if m8c else "NOT FOUND")

# ── 4. 生效六路 A–F（SESSION_START §6.4）──────────────────────────
labels = {"A": r"^A 錨重寫", "B": r"^B 乘積譜索引", "C": r"^C 真空能指數",
          "D": r"^D ★歷史邊界條件", "E": r"^E 穹頂重定義", "F": r"^F 誠實退路"}
found = {}
for lab, pat in labels.items():
    g = grab("start", pat, maxlines=1)
    found[lab] = g[0] if g else None
chk("4.1 §6.4 六路 A–F 逐字在檔", all(v for v in found.values()),
    "".join(k for k, v in found.items() if v) + " 缺失:" + "".join(k for k, v in found.items() if not v))

# B/C/E 之指派句
chk("4.2 §6.4 B → M26", len(grab("start", r"B 乘積譜索引 ⟹ 交 M26")) >= 1, "")
chk("4.3 §6.4 C → O86", len(grab("start", r"C 真空能指數 ⟹ O86")) >= 1, "")
chk("4.4 §6.4 E → M24", len(grab("start", r"E 穹頂重定義.*M24")) >= 1, "")

# ── 5. 各活路線之 corpus 根（D 之時間錨、C 之 Λ_eff 形式）─────────
o51t = grab("o51", r"t_true = 131×T_sync\+τ = 11,100\.64 Gyr")
chk("5.1 O51 §七 t_true = 131·T_sync+τ（D 之根）", len(o51t) == 1, f"L{o51t[0][0]}" if o51t else "NOT FOUND")
o86l = grab("o86", r"Λ_eff = 8πGρ_Λ = 8π M_Pl² e\^\{−V_Λ\}")
chk("5.2 O86 §1.2 Λ_eff = 8πM_Pl²e^{−V_Λ}（C 之根）", len(o86l) == 1, f"L{o86l[0][0]}" if o86l else "NOT FOUND")

# ── 6. 禁區路線不得入選（T1 之否定檢查）──────────────────────────
FORBIDDEN = ["零點重構", "φ^x 反解", "φ 階梯", "計數族", "單底冪律", "行列式"]
dead = grab("m14_55", r"φ 冪族（K_φ 事前凍結）|φ 冪族")
chk("6.1 docs/55 §二 死區含 φ 冪族", len(dead) >= 1, "")
m25t5 = grab("m25_fr", r"標度定理 M25-T5")
chk("6.2 M25-T5 零點重構否證條文在檔", len(m25t5) >= 1, "")
m26t2 = grab("m26_fr", r"狀態: 🔴 否證")
chk("6.3 M26 = 否證（B 之路線已死）", len(m26t2) == 1, "")

# ── 7. 路線表落檔 ────────────────────────────────────────────────
routes = {
    "two_live": [
        {"id": "(i)", "text": "樣本外預言路線：候選須同時預言一個未用過之獨立量（H₀／質量比／η_B）",
         "src": "m14/docs/55 §七 L%d" % r_i[0][0], "type": "meta-criterion",
         "note": "非獨立路線：無候選則無所指；單靠吻合 f_t σ 上限 ~2.4σ ⟹ 不可升格"},
        {"id": "(ii)", "text": "K_tree 分形遞歸（MERA）：d_eff 由遞歸深度定義，γ_n(88)=γ̃_{2n}(176)",
         "src": "m14/docs/55 §七 L%d" % r_ii[0][0], "type": "tree-sector",
         "note": "樹扇區；M30 不推，register 交 M26（MERA 未做）"},
    ],
    "effective_six": [
        {"id": "A", "text": "錨重寫：N_O38 之算子身份", "src": "M30 START §6.4 L%d" % found["A"][0],
         "owner": "M30", "order": 1, "cost": "低"},
        {"id": "D", "text": "歷史邊界條件（時間錨）：τ 之結構身份", "src": "M30 START §6.4 L%d" % found["D"][0],
         "owner": "M30", "order": 2, "cost": "中"},
        {"id": "C", "text": "真空能指數：V_Λ ↔ M₀ 接駁", "src": "M30 START §6.4 L%d" % found["C"][0],
         "owner": "M30", "order": 3, "cost": "中"},
        {"id": "B", "text": "乘積譜索引（M₀ 作 λ_{n,m} 之一點）", "src": "M30 START §6.4 L%d" % found["B"][0],
         "owner": "M26", "order": 4, "cost": "交"},
        {"id": "E", "text": "穹頂重定義（大數＝計數／層數）", "src": "M30 START §6.4 L%d" % found["E"][0],
         "owner": "M24", "order": 5, "cost": "交"},
        {"id": "F", "text": "誠實退路：承認 M₀ 含一個外部輸入，明示非推導", "src": "M30 START §6.4 L%d" % found["F"][0],
         "owner": "M30", "order": 6, "cost": "收"},
    ],
}
chk("7.1 路線表無禁區項", not any(f in r["text"] for r in routes["effective_six"] + routes["two_live"]
                                for f in FORBIDDEN), "")
chk("7.2 六路次序 = A→D→C→B→E→F", [r["id"] for r in routes["effective_six"]] == ["A", "D", "C", "B", "E", "F"], "")

out = {"routes": routes, "source_paths": {"v11": V11, "v10": V10},
       "pass": len(P), "fail": len(F), "failed": F}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "01_routes.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"\n=== M30/01 路線抄實：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
