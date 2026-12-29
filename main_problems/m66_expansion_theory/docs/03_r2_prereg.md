# M66 R2 — T2 預註冊：D_A 慣例裁決＋距離對偶（跑前凍結）

> 凍結時間：2026-12-29（跑 `scripts/02_r2_convention.py` 之前）
> 任務：T2（`01_problem_record.md` §四）｜承接 R1 `docs/02_r1_result.md` AA1

## 一、問題

v10 O76 寫「`D_L = (1+z)·D_A`，Etherington `(1+z)²` 失效」〔O76 `final_result.md:18`〕，
並把它列為可證偽預言「`D_L/D_A = (1+z)^1 ≠ (1+z)²`」〔同檔 :69〕。
但 O76 之 `D_A(ℓ)` 同時用於擬合 **DESI 之 `D_M/r_d`**〔O76 `scripts/29_gemini_verification.py:395`〕。
本輪要裁決：O76 之 `D_A` 係 **comoving 橫向距離 `D_M`**，抑或**角直徑距離 `d_A`**？
兩種讀法決定「Etherington 失效」係真預言抑或口徑假象。

## 二、前提（只讀，已閉合）

```text
P1  v10 O76 final_result.md:16-18：1+z=4^ℓ；D_A(ℓ)=R_world(1−4^{−ℓ})E(ℓ)，E=ℓ+1.11911398；
      D_L=(1+z)D_A；「Etherington (1+z)² 失效」
P2  v10 O76 scripts/03_pantheon_duel.py:9：μ(z)=5log10((1+z)·D_app(ℓ)/10pc) ⟹ D_L=(1+z)D_A
P3  v10 O76 scripts/29_gemini_verification.py:388-399：6 個 DESI tracer 之 obs = D_M/r_d；
      pred = R(1−4^{−ℓ})(ℓ+b)/r_d；r_d = πR_world/88（v10 O127）⟹ R/r_d = 88/π
P4  v11 M6（以 R_world 為錨之量 r_d／λ_sync／D_A 不乘 (1−π/44)）
```

## 三、假設

```text
H1  O76 之 D_A ≡ D_M（comoving 橫向距離）⟹ DESI 擬合一致（χ² ≈ 2.45/6）
    ⟹ 同一慣例下 D_L = (1+z)D_M 與 ΛCDM 同式 ⟹ 「Etherington 失效」= 口徑 artifact
H2  O76 之 D_A ≡ d_A（角直徑）⟹ 預言 D_M = (1+z)D_A ⟹ 與 DESI 之 D_M/r_d 比較必須乘 (1+z)
    ⟹ χ² 爆升（被 DESI 排除）
```

## 四、判據（G1–G5；門檻寫死）

```text
G1  6 個 DESI tracer：pred = (88/π)(1−4^{−ℓ})(ℓ+b)，ℓ=log₄(1+z)；χ² 重現 ≈ 2.4528（容差 0.05）
G2  H2 讀法：pred_H2 = (1+z)·pred ⟹ χ²_H2 > 100（被排除）
G3  恆等式（Fraction 精確）：d_A ≡ D_M/(1+z) ⟹ D_L=(1+z)D_M ⟹ D_L/d_A = (1+z)²
    （即 Etherington 在同一組量下【成立】）
G4  「口徑」判：O76 之 D_L/D_A 式在 D_A≡D_M 下與 ΛCDM 之 D_L/D_M 式逐字相同（同一函數形）
G5  判詞層級：若 G1–G4 全 PASS ⟹ T2 判 🟡「D_A = comoving D_M；『Etherington 失效』撤回作物理預言
    （保留作口徑註記）；IDCM vs ΛCDM 之真判別 = D_M(z) 形狀（z–ℓ 映射）」
```

## 五、禁區

```text
Z1 禁重做 Pantheon+ 擬合（只引用 O76 數字，且引其限定 K10）
Z2 禁改 O76 或任何 v10 檔（判詞只落 M66；v10 只讀）
Z3 禁把「口徑差」寫成「O76 錯」——寫成【同一式、兩慣例】
Z4 禁把「D_L/D_A=(1+z)」升格為可證偽預言（本輪正是要判佢唔係）
```
