# M66 docs/41 — R13 預註冊（2026-12-31）：新增兩個獨立 SN 編譯（DES-SN5YR＋Union3）

> 調律者：「①」（＝加多兩個獨立探針再擰緊 m 聯合輪廓）
> ⚠️ 後驗標記：探勘數字先行在 scratch 見過（DES χ²~1704、U3 χ²~56）；本輪照實補預註冊，
>    判據以下跑前凍結。
> 數據：DES-SN5YR（des-science 4_DISTANCES_COVMAT；DES-Dovekie_HD.csv 1820 SNe ＋ STAT+SYS.npz 反協方差 triu）
>       Union3（rubind/union3_release；mu_mat_union3_cosmo=2_mu.fits，22 節點、mu ＋ 反協方差）
> 模型：μ(z) = 5 log10[(1+z)·R(1−4^{−ℓ})E(ℓ)] + 25 + ΔM（ΔM 解析擬合，單一 nuisance）
>       E(ℓ) = 1 + ℓ + A(⟨sec⟩_{1..K(z)} − 1)(1 − 4^{−mℓ})，A=1 為結構值
> 判據：

```text
Y1  數據完整性：DES 1820 行 = nsn；cov 長度 = n(n+1)/2；U3 22 bin、z 遞增、對角 σ 0.01–0.05
Y2  DES（A=1）：χ²(m=5,6,7) 與 χ²/dof（dof=1818）——容差判 χ²/dof < 1
Y3  Union3（A=1）：χ²(m=5,6,7)（dof=20）——判 p < 0.01 ⟹ 張力成立
Y4  振幅掃 A（0→1，m=6）：兩 SN 集 χ² 單調升；Δχ² = χ²(1)−χ²(0) ≥ 30
Y5  ΛCDM 診斷（只作參照，非 kill criterion）：DES/U3 最佳 χ²
Y6  m 判別：DES 與 U3 之 Δχ²(m=5↔7) ≤ 10 ⟹ m 仍不可判
```
