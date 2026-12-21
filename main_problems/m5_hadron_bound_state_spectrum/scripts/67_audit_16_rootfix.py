#!/usr/bin/python3
"""M5 scripts/67 — 修 AUDIT 發還：`scripts/16` 之 ROOT 不得由 cwd 推導（跨記錄寫入隔離）

發還原文（AUDIT session 2026-12-21T19:44）：
  `scripts/16` L24 `ROOT=Path.cwd() if (cwd/README.md).exists()` —— 喺邊個記錄目錄執行就寫邊個目錄嘅 README。

判定項（逐條對應 docs/66）：
  X1 靜態：`scripts/16` 源碼**不得**出現 `Path.cwd()`／`os.getcwd()` 作 ROOT 來源
  X2 動態（核心）：由**含 README.md 之外部目錄**（臨時目錄，等價「他記錄」）作 cwd 執行 `16 --root-only`
     ⟹ 必須印出**本記錄**目錄，**不得**印出該臨時目錄（判準與佈局無關：審計複本下亦成立）
  X3 隔離：以 X2 之 ROOT 模擬寫入路徑 `ROOT/data/16_verification.json`，其屬主目錄必為本記錄
  X4 回歸：本記錄目錄作 cwd 亦得同一 ROOT（兩 cwd 同值 ⟹ cwd 完全無關）
  X5 輸出位置：`16` 全檔僅一處實寫 `16_verification.json`，且以 ROOT 為基
  X6 佈局回歸（核心二）：模擬審計複本佈局（`work/16.py` ＋ `work/README.md`）執行
     ⟹ ROOT 必須為該複本根（`work`），否則審計沙箱內 PDG 輸入找不到、全量重跑必敗

數據來源：本檔自算（subprocess 實跑；臨時目錄自動清除）；不改任何記錄檔。
輸出：data/67_audit_16_rootfix.json
"""
import json
import os
import shutil
import subprocess
import tempfile

PY = "/usr/bin/python3"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "scripts" else HERE
S16 = os.path.join(ROOT, "scripts", "16_independent_verification.py")

out = {}

# ---- X1 靜態 ----
src = open(S16, encoding="utf-8").read()
root_lines = [ln.strip() for ln in src.splitlines() if ln.strip().startswith("ROOT =")]
bad = [ln for ln in root_lines if "Path.cwd()" in ln or "getcwd(" in ln]
from_file = any("__file__" in ln or "_here" in ln for ln in root_lines)
out["X1"] = {"n_root_defs": len(root_lines), "cwd_based": bad, "from_file": from_file,
             "clean": (not bad) and bool(root_lines) and from_file}

# ---- X2 動態：外部含 README 之臨時目錄（等價他記錄、與佈局無關）----
tmp = tempfile.mkdtemp(prefix="m5_foreign_cwd_")
try:
    with open(os.path.join(tmp, "README.md"), "w") as fh:
        fh.write("foreign record stand-in\n")
    r_f = subprocess.run([PY, S16, "--root-only"], cwd=tmp, capture_output=True, text=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
root_f = r_f.stdout.strip()
out["X2"] = {"cwd_kind": "temp-dir-with-README",
             "rc": r_f.returncode,
             "is_record": os.path.realpath(root_f) == os.path.realpath(ROOT),
             "not_temp": not root_f.startswith(os.path.realpath(tempfile.gettempdir())),
             "stderr": r_f.stderr.strip()[:160]}

# ---- X3 隔離（只算路徑，不寫檔）----
target = os.path.join(root_f, "data", "16_verification.json")
owner = os.path.dirname(os.path.dirname(target))
out["X3"] = {"owner_is_record": os.path.realpath(owner) == os.path.realpath(ROOT),
             "wrote_nothing": True}

# ---- X4 回歸 ----
r_m = subprocess.run([PY, S16, "--root-only"], cwd=ROOT, capture_output=True, text=True)
root_m = r_m.stdout.strip()
out["X4"] = {"rc": r_m.returncode,
             "same_as_foreign_cwd_run": os.path.realpath(root_m) == os.path.realpath(root_f),
             "is_record": os.path.realpath(root_m) == os.path.realpath(ROOT)}

# ---- X6 佈局回歸：審計複本（work/16.py ＋ work/README.md）----
tmp2 = tempfile.mkdtemp(prefix="m5_sandbox_layout_")
try:
    work = os.path.join(tmp2, "work")
    os.makedirs(work)
    with open(os.path.join(work, "README.md"), "w") as fh:
        fh.write("sandbox copy stand-in\n")
    shutil.copy(S16, os.path.join(work, "16_independent_verification.py"))
    r_s = subprocess.run([PY, os.path.join(work, "16_independent_verification.py"), "--root-only"],
                         cwd=tmp2, capture_output=True, text=True)
    root_s = r_s.stdout.strip()
    expect_s = os.path.realpath(work)
finally:
    shutil.rmtree(tmp2, ignore_errors=True)
out["X6"] = {"rc": r_s.returncode,
             "resolves_to_copy_root": os.path.realpath(root_s) == expect_s,
             "stderr": r_s.stderr.strip()[:160]}

# ---- X5 寫入點 ----
writes = [ln.strip() for ln in src.splitlines()
          if "16_verification.json" in ln and "open(" in ln and '"w"' in ln]
mentions = [ln.strip() for ln in src.splitlines() if "16_verification.json" in ln]
out["X5"] = {"n_write_lines": len(writes), "n_mentions": len(mentions),
             "all_via_root": len(writes) == 1 and "ROOT" in writes[0]}

with open(os.path.join(ROOT, "data", "67_audit_16_rootfix.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[X1] ROOT 定義 %d 行；含 cwd 者 %s ⟹ 無 cwd 依賴 = %s"
      % (out["X1"]["n_root_defs"], bad if bad else "無", out["X1"]["clean"]))
print("[X2] 由含 README 之外部目錄執行 ⟹ ROOT 屬本記錄 = %s、非臨時目錄 = %s（rc=%d）"
      % (out["X2"]["is_record"], out["X2"]["not_temp"], out["X2"]["rc"]))
print("[X3] 模擬寫入目標屬主為本記錄 = %s（不印路徑名，保持佈局無關）" % out["X3"]["owner_is_record"])
print("[X4] 本記錄目錄執行 ⟹ 與外部 cwd 同值 = %s、屬本記錄 = %s"
      % (out["X4"]["same_as_foreign_cwd_run"], out["X4"]["is_record"]))
print("[X5] 實寫 16_verification.json = %d 處（提述 %d 處）⟹ 全經 ROOT = %s"
      % (out["X5"]["n_write_lines"], out["X5"]["n_mentions"] - out["X5"]["n_write_lines"], out["X5"]["all_via_root"]))
print("[X6] 審計複本佈局（work/16.py）⟹ ROOT 落於複本根 = %s（rc=%d）"
      % (out["X6"]["resolves_to_copy_root"], out["X6"]["rc"]))
print("\n-> data/67_audit_16_rootfix.json")
