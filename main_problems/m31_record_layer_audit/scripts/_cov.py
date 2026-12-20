# -*- coding: utf-8 -*-
"""M31 — 覆蓋判別共用（唔計入正典支：檔名以 _ 開頭，不入 [0-9][0-9]_*.py glob）

用途：掃描器報「命中／forbidden／unknown」時，若該命中位處**更正語境**，屬「已被覆蓋之引述」
而非新缺陷。只計未覆蓋者為真缺陷。

三類覆蓋語境（由近到遠）：
  ① 行窗型：同行／±2 行內有 MARK（逐行註記，如 M22 :15–17「本列為歷史記載」）
  ② 節級型：所屬章節標題含 MARK（正名節／層級更正節通篇引用舊值，如 M4 §50.1 六行表、M13 §三十三）
  ③ 檔級型：該檔任何一行為「全域正名宣告」（正名／讀作 ＋ 一律／凡／本節／全部）
     —— 實錄：M4 01:1379「原文不動，本節為權威」、M11 docs/22 全檔、M12 01:259

★ 三次同一病之教訓（唔可再犯）：
  ① M4 用「記號正名」、M11 用「讀作」，我初版只認「一律／全部」⟹ 假 open（N_d 11 行）
  ② 上游依判詞補正名節後，舊值出現次數反而【上升】（正名節必然引用舊值）
     ⟹ 絕對計數判據（命中 ≤ 20、forbidden ≤ 60）會因「修復」而 FAIL
  ③ 快照式漂移閘在並行編輯之語料上恆 FAIL ⟹ 須改指紋語義

用法：
    from _cov import covered, file_blanket
    lines = txt.split("\\n")
    covered(lines, i)      # i 為 0-based 行號，含節級＋檔級判定
    file_blanket(lines)    # 檔級獨立查詢
"""
MARK = (
    "正名", "讀作", "读作", "歷史記載", "历史记载", "已作廢", "已作废", "作廢", "作废",
    "原文不動", "原文一字不動", "原文未動", "舊值", "旧值", "撤回", "已改", "已更正",
    "層無關", "錯位", "誤植", "更正節", "判詞不變", "非數值", "本節為權威",
    "誤讀", "误读", "易誤讀", "易誤读",   # 2026-12-21：m17「原文…易誤讀為 N_d = 88」屬更正語境
    "DOWNGRADED", "SUPERSEDED", "RETRACTED", "deprecated",
)
# 反證／否定語境：該行正在【證明某值不可用】，屬引用而非主張
REFUTE = ("178", "≠ 90", "≠90", "不等於", "不可用", "誤寫", "反證", "殘留", "✗", "不得再有",
          "差 88", "差異 88", "不能", "錯）", "（錯", "錯誤", "矛盾",
          "命名衝突", "符號雙義", "nd88", "ND88")   # 反證／量測輸出（counts 變數）
BLANKET_KW = ("一律", "凡", "本節", "全部", "全檔", "本檔", "本文件", "通篇")
SCOPE_KW = ("N_d", "N_d = 88", "N_d=88", "88", "m_h", "λ", "Ω")


def file_blanket(lines):
    """檔內是否有全域正名宣告（正名／讀作 ＋ 一律／凡／本節／全部）"""
    for ln in lines:
        if not any(k in ln for k in ("正名", "讀作", "读作", "記號更正", "本節為權威")):
            continue
        if any(k in ln for k in BLANKET_KW):
            return True
    return False


def covered(lines, i, win=2):
    """行 i（0-based）是否處於更正語境（行窗 → 節標題 → 檔級宣告）"""
    lo = max(0, i - win)
    hi = min(len(lines), i + win + 1)
    seg = "\n".join(lines[lo:hi])
    if any(m in seg for m in MARK):
        return True
    if any(m in seg for m in REFUTE):      # 反證語境（N_d = 88 ⟹ 178 ✗ 一類）
        return True
    for j in range(i, -1, -1):
        ln = lines[j].lstrip()
        if ln.startswith("#"):
            if any(m in ln for m in MARK):
                return True
            break
    return file_blanket(lines)


def split_counts(flags):
    """flags: [bool covered, ...] ⟹ (raw, uncovered)"""
    return len(flags), sum(1 for c in flags if not c)


if __name__ == "__main__":
    # 自檢：走全庫，列出「有檔級正名宣告」之檔（不作判據，只供核對）
    import os
    ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
    n = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup", "__pycache__")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            try:
                L = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            if file_blanket(L):
                n += 1
                if n <= 12:
                    print("BLANKET", os.path.relpath(os.path.join(dp, f), ROOT))
    print(f"合計檔級正名宣告 {n} 檔")