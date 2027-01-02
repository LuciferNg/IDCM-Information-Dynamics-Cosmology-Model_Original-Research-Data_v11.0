# M67 — SESSION START（接手用）

## §0 第一動作（接手 session）

```text
1. 讀 01_problem_record.md（§二 已封四路、§三 K1–K10、§四 Q1–Q4、§五 判準 P1–P4、§六 禁區 Z1–Z9）
2. 讀 M57 側來源：docs/53_r29_prereg.md、docs/54_r29_result.md（index ≡ 0 之 no-go 全文）、docs/56_r30_parasitic_handoffs.md
3. 讀 register：register.py status --pid M67（入向）；三條語料 handoff 在 M65／M52／M58 側
4. 凍結 Q1–Q4 之定義（先寫 docs/01_prereg，再寫 scripts/01）
```

## §1 核心數值（已核，直接可用）

```text
N = 88（站）；N_d = 44；γ_n = 4 sin²(πn/88)（n = 1..44）；Σγ = 90；Σγ_half = 88
R29（已核）：D = S − S⁻¹；Γ = diag((−1)^j)；{Γ,D} = 0；
  index = dim ker D₊ − dim ker D₋ = 0（週期 (1,1)｜反週期 (0,0)｜扭結 α (0,0)）
v10 O265 kink：θ_min = −88.489°、m_k = 0.08211、E_BPS = 40.855、格點 Q = 0.99724
M58 疇壁：σ^(1/3) = 35.152 MeV（超 CMB 界 0.81 MeV 43.4×）；π₁ = 0（無弦）
反常：O124／O85 —— 8 反常 = 0；Y = T₃R + (B−L)/2；b₀ = 7、b₁ = 26
```

## §2 十條陷阱

```text
T1  R29 之 no-go 只依【最近鄰、無 mass、均勻背景】—— 不要把它當成「一切 index 皆 0」
T2  {Γ,D} = 0 一旦加 mass／空間依賴背景即破 ⟹ 不可再用 ΓDΓ = −D 之對稱論證
T3  週期環上 kink 必須 kink–antikink 成對 ⟹ Δθ 總和 = 0 ⟹ 全域 index 0
T4  Goldstone–Wilczek Q = Δθ/2π：環上 winding 為整數 k ⟹ Q = k（分數 1/2 只屬開放鏈）
T5  禁「同值 = 同一身份」（Z7）
T6  禁事後凑：先凍結判準（P1–P4）再算
T7  禁把 ℤ₂ 荷（永久輸入，M65 R22）當已導出（Z8）
T8  禁改 M57／M52／M58／M65／M50 檔案（只可 register handoff）（Z6）
T9  禁跨版本推送（v11 ↛ v10）（Z4）；v10 語料只讀
T10 禁新增扇區（k 5→6）作為逃生（Z1）
```

## §3 環境

```text
python：/usr/bin/python3（background shell 之 python3 係 miniforge，缺 numpy）
PYTHONDONTWRITEBYTECODE=1；terminal timeout ≤ 600
精確：Fraction／ℚ(√5)；浮點只用於明示數值核對
目錄格式：docs/NN_rNN_prereg.md → scripts/NN_*.py → data/NN → logs/NN → docs/NN_rNN_result.md
```

## §4 交付格式

```text
每輪：預註冊（判準 P／判死線 D）→ 腳本（gate PASS/FAIL 打印）→ data json ＋ logs txt → result doc
FAIL 原樣保留；更正 append-only
```

## §5 邊界

```text
本 M 只開不推（狀態 registered）；開檔 session = M57（20261225_015924_ea26ff）
所有「新輸入」須明文申報（Z9）：fermion↔凝聚相 Yukawa、kink 背景、flux
```
