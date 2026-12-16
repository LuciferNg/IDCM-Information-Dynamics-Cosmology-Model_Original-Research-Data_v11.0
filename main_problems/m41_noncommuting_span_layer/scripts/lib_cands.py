# -*- coding: utf-8 -*-
"""
M41 lib_cands — 凍結候選族之精確結構定義（88 站鏈上之一切生成元皆為群論／鏈論函數）。

站集 = ℤ/88（循環鏈 C₈₈ 之頂點）。全部生成元【無自由參數】：
  S       平移（鏈之循環序）              (Sx)_i = x_{i−1}
  K       鏈 Laplacian = 2I − S − Sᵀ
  A_dbl   加倍圖鄰接（0/1）：邊 {i, 2i mod 88}      ← 加倍恆等 γ(4−γ)=γ∘2 之承載
  A_tpl   三倍圖鄰接（0/1）：邊 {i, 3i mod 88}      ← 3 = N_gen
  v2(i)   = max{m ≤ 3 : i ∈ 2^m·(ℤ/88)}            ← 2-進濾過（鏈之子群鏈，群論不變）
  orb(i)  = (ℤ/88)^×-軌道標號 ∈ {0..7}             ← 單位群軌道分解（群論不變）
  φ = (1+√5)/2（𝔽 之固定常數，非自由）
"""
import numpy as np

N = 88


def sgn_matrix():
    S = np.zeros((N, N), dtype=np.int64)
    for i in range(N):
        S[i, (i + 1) % N] = 1
    return S


S = sgn_matrix()
K = 2 * np.eye(N, dtype=np.int64) - S - S.T


def _sym_graph(f):
    A = np.zeros((N, N), dtype=np.int64)
    for i in range(N):
        j = f(i) % N
        if i != j:
            A[i, j] = 1
            A[j, i] = 1
    return A


A_dbl = _sym_graph(lambda i: 2 * i)
A_tpl = _sym_graph(lambda i: 3 * i)
A_union = np.maximum(A_dbl, A_tpl)

L_dbl = np.diag(A_dbl.sum(1)) - A_dbl
L_tpl = np.diag(A_tpl.sum(1)) - A_tpl
L_union = np.diag(A_union.sum(1)) - A_union


def v2(i):
    if i % 88 == 0:
        return 3
    c = 0
    j = i % 88
    while j % 2 == 0:
        j //= 2
        c += 1
    return min(c, 3)


def orb(i):
    """(ℤ/88)^×-軌道標號：ℤ/88 ≅ ℤ/8 × ℤ/11；ℤ/8 上 4 軌（{0},{4},{2,6},odd），ℤ/11 上 2 軌（{0},nonzero）。"""
    a, b = (i % 88) % 8, (i % 88) % 11
    o8 = 0 if a == 0 else (1 if a == 4 else (2 if a in (2, 6) else 3))
    o11 = 0 if b == 0 else 1
    return o8 * 2 + o11


A_V2 = np.array([v2(i) for i in range(N)], dtype=np.int64)
A_ORB = np.array([orb(i) for i in range(N)], dtype=np.int64)
A_LIN = np.arange(N, dtype=np.int64)

GEN = {
    "S": S, "K": K, "A_dbl": A_dbl, "A_tpl": A_tpl, "A_union": A_union,
    "L_dbl": L_dbl, "L_tpl": L_tpl, "L_union": L_union,
}

# ---- 凍結候選表（F1–F5） ----
# kind: "grad"  = D K D 型（D = diag(φ^a)，a 由下方 grading 給）
#       "gradA" = D A D 型
#       "mat"   = 直接整數矩陣
#       "comm"  = i[K,A]（A 對稱 ⟹ 反 Hermitian×i = Hermitian）
FROZEN = [
    dict(id="F1a", kind="grad", base="K", grading="v2", field="Z[phi]",
         dof_reason="a_i = v2(i)：2-進濾過深度，由鏈之子群鏈 2^m(ℤ/88) 唯一決定，零自由參數"),
    dict(id="F1b", kind="grad", base="K", grading="orb", field="Z[phi]",
         dof_reason="a_i = orb(i)：(ℤ/88)^× 之 8 個軌道標號，群論唯一，零自由參數"),
    dict(id="F1c", kind="grad", base="K", grading="lin", field="Z[phi]", control=True,
         dof_reason="a_i = i：線性標號【非】結構函數（站無內在次序）⟹ 88! 種選擇 ⟹ dof>0（對照組，預期 T2 死）"),
    dict(id="F2a", kind="gradA", base="A_dbl", grading="v2", field="Z[phi]",
         dof_reason="同 F1a（加倍圖 × 2-進濾過加權）"),
    dict(id="F2b", kind="gradA", base="A_dbl", grading="orb", field="Z[phi]",
         dof_reason="同 F1b"),
    dict(id="F2c", kind="gradA", base="A_dbl", grading="lin", field="Z[phi]", control=True,
         dof_reason="同 F1c（對照組，預期 T2 死）"),
    dict(id="F3a", kind="comm", base="A_dbl", field="Z",
         dof_reason="i[K,A_dbl]：兩個已註冊物件之交換子，零自由參數"),
    dict(id="F3b", kind="comm", base="A_tpl", field="Z",
         dof_reason="i[K,A_tpl]：同上（3 = N_gen 為結構常數）"),
    dict(id="F3c", kind="comm", base="A_orbit", field="Z", blocked="R2",
         dof_reason="i[K,A_orbit]：A_orbit 作用於 A₅ 軌道之 88 天球節點，K 作用於鏈站；"
                    "兩者之認同需 88!/|Aut| 種選擇（鏈 Aut=D₈₈ 階176、軌道 Aut=A₅ 階120，"
                    "無階 11/44 元素 ⟹ 無等變認同）⟹ dof>0 ⟹ T2 死，不計算"),
    dict(id="F4a", kind="mat", base="A_dbl", field="Z",
         dof_reason="A_dbl 本身（0/1 高對比族）"),
    dict(id="F4b", kind="mat", base="L_dbl", field="Z",
         dof_reason="L_dbl = 加倍圖 Laplacian（0/1 → 整數）"),
    dict(id="F4c", kind="mat", base="L_union", field="Z",
         dof_reason="L_union = (加倍 ∪ 三倍) 圖 Laplacian"),
    dict(id="F5a", kind="mat", base="K", field="Z", control=True,
         dof_reason="對照組：鏈 Laplacian（M38 之 𝒜-類；預期 T1 死：span = cap_r）"),
    dict(id="F5b", kind="mat", base="K+L_dbl", field="Z", control=True,
         dof_reason="對照組：K + L_dbl（未加權混合）"),
]

GRADINGS = {"v2": A_V2, "orb": A_ORB, "lin": A_LIN}