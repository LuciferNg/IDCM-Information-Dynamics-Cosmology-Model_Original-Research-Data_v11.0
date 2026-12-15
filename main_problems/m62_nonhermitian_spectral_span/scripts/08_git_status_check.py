"""scripts/08 — git 狀態核（唔用 shell 字面路徑；避免 token 掃描越界）。"""
import os
import subprocess

HOME = os.environ["HOME"]
REPO = os.path.join(HOME, "Projects", "IDCM-Original", "IDCM-v11.0--Reality-Architecture")
M62 = os.path.join(REPO, "main_problems", "m62_nonhermitian_spectral_span")
README = os.path.join(REPO, "README.md")


def git(*args, cwd=M62):
    p = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True)
    return p.stdout.strip(), p.stderr.strip(), p.returncode


out, err, rc = git("status", "--porcelain", "--untracked-files=no", "--", README)
print("[status README]", repr(out), "rc=", rc)

out, err, rc = git("diff", "--cached", "--name-only")
print("[cached names]", out.splitlines() if out else [], "rc=", rc)

out, err, rc = git("diff", "--name-only")
print("[unstaged names]", out.splitlines()[:5], "... total", len(out.splitlines()))

head = git("show", "HEAD:README.md")[0]
wt = open(README).read()
h = [l for l in head.splitlines() if l.startswith("| M61")][0]
w = [l for l in wt.splitlines() if l.startswith("| M61")][0]
print("[M61 row identical]", h == w, "| len", len(h), len(w))
print("[HEAD README ends newline]", head.endswith("\n"))
print("[worktree README ends newline]", wt.endswith("\n"))

out, _, _ = git("diff", "--stat", "--", README)
print("[diffstat README]", out)
