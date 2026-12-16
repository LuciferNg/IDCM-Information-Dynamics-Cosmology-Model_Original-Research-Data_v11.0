#!/usr/bin/env python3
"""第二十五輪：入向 handoff 處理（M6 投影使用規則 ＋ M16 σ 對賬）

背景（v11→v11，2026-12-04 M6 `m6/docs/28_handoff_round2.md`）：
  M6 判死 `(1−π/44)` 投影之適用範圍 —— 對 H₀ 必用、對 R_world 錨定量必不用。
  本輪任務：獨立重算其三個判死數字，並核本 M 之 ω_b 鏈是否違規。

紀律：外部輸入（r_d、Planck σ、M6/M16 報值）逐項標明；本 M 結論一律自行重算。
"""
import mpmath as mp
mp.mp.dps = 40

PASS = FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  [PASS] {name}  {detail}")
    else:  FAIL += 1; print(f"  [FAIL] {name}  {detail}")

print("=" * 78)
print("§P1 ω_ring 與 h 之兩步鏈（M6 規則 ii 之基礎）")
OMEGA_RING = mp.mpf("72.590027")          # c = R_world·ω_ring ⟹ ω_ring（M6 定義側）
PROJ = 1 - mp.pi/44
h_cmb = (OMEGA_RING/100) * PROJ
print(f"  ω_ring = {mp.nstr(OMEGA_RING, 9)} km/s/Mpc ; 1−π/44 = {mp.nstr(PROJ, 10)}")
print(f"  h_cmb  = {mp.nstr(h_cmb, 10)}")
chk("h_cmb 落於 0.674071（dev < 1e-6）", abs(h_cmb - mp.mpf("0.674071")) < 1e-6,
    f"dev {mp.nstr(abs(h_cmb-mp.mpf('0.674071')), 3)}")

print("\n§P2 M6 ① r_d 不含投影（外部輸入 r_d = 147.438568 Mpc、eBOSS 147.78±0.35）")
RD = mp.mpf("147.438568")
EBOSS, E_SIG = mp.mpf("147.78"), mp.mpf("0.35")
z_rd_ok = (RD - EBOSS)/E_SIG
print(f"  r_d = {mp.nstr(RD, 9)} Mpc ⟹ z = {mp.nstr(z_rd_ok, 5)}（dev {mp.nstr((RD-EBOSS)/EBOSS*100, 4)}%）")
chk("r_d 直用 vs eBOSS |z| < 1.5", abs(z_rd_ok) < 1.5, f"z = {mp.nstr(z_rd_ok, 4)}")

print("\n§P3 M6 ② 錯加投影 ⟹ 被排除（本 M 重算）")
rd_wrong = RD * PROJ
z_rd_bad = (rd_wrong - EBOSS)/E_SIG
print(f"  r_d·(1−π/44) = {mp.nstr(rd_wrong, 9)} Mpc ⟹ z = {mp.nstr(z_rd_bad, 6)}"
      f"（dev {mp.nstr((rd_wrong-EBOSS)/EBOSS*100, 5)}%）")
chk("錯加投影 |z| > 20（判死）", abs(z_rd_bad) > 20, f"|z| = {mp.nstr(abs(z_rd_bad), 5)}")

print("\n§P4 M6 ③ ω_ring 直當 H₀（不加投影）⟹ 被排除")
PL_H, PL_S = mp.mpf("67.36"), mp.mpf("0.54")
z_ring_bad = (OMEGA_RING - PL_H)/PL_S
print(f"  ω_ring = {mp.nstr(OMEGA_RING, 9)} vs Planck {mp.nstr(PL_H,5)}±{mp.nstr(PL_S,3)}"
      f" ⟹ z = {mp.nstr(z_ring_bad, 5)}")
chk("直當 H₀ |z| > 5（判死）", abs(z_ring_bad) > 5, f"|z| = {mp.nstr(abs(z_ring_bad), 4)}")

print("\n§P5 本 M 鏈之合規性（規則 ii：與 H₀^CMB 比對必用投影）")
h_anchor = mp.mpf("0.674071")
omega_b = (mp.mpf(3)/60) * h_anchor**2
print(f"  ω_b = (3/60)·h² = {mp.nstr(omega_b, 12)} （h 含投影 ⟹ 合規）")
chk("ω_b 用 h（含投影）非 ω_ring/100", abs(omega_b - mp.mpf("0.0227186")) < 5e-7,
    f"ω_b = {mp.nstr(omega_b, 10)}")

print("\n§P6 規則 i 對本 M 之作用面（r_d／λ_sync／D_A 錨定量）")
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
anchors = ("r_d", "lambda_sync", "λ_sync", "D_A", "R_world")
proj_pat = re.compile(r"pi/44|π/44")
hits = []
for p in sorted(ROOT.glob("scripts/*.py")):
    if p.name == "25_round25_handoff_projection.py":
        continue
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if proj_pat.search(line) and any(a in line for a in anchors):
            hits.append(f"{p.name}:{i}")
print(f"  同檔同行同時出現（錨定量 ∧ π/44）之點 = {len(hits)} {hits}")
chk("本 M 無「錨定量 × 投影」誤用", not hits, f"{len(hits)} 處")

print("\n§P7 M16 σ 對賬（k·h 乘積判同一軸）")
k_mine, k_m16 = mp.mpf("1.01558"), mp.mpf("1.014164")
p1, p2 = k_mine*h_cmb, k_m16*mp.mpf("0.67494")
print(f"  k(本 M)·h = {mp.nstr(p1, 10)} ; k(M16)·h(反解) = {mp.nstr(p2, 10)}"
      f" ⟹ rel {mp.nstr((p1-p2)/p1, 3)}")
chk("兩側 k·h 一致（rel < 1e-3）⟹ 差屬 k 軸非 h 錯", abs((p1-p2)/p1) < 1e-3,
    f"rel {mp.nstr(abs((p1-p2)/p1), 3)}")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)