# M42 docs/01 — 六篇手稿到底證了什麼（精確抽取）

**來源**：OpenAI Math Release, family 381, 2026-12-04，`github.com/openai/math`。六篇 ＋ 一份 Lean，共約 465 頁，作者欄一律 `OpenAI`，無具名作者。
**狀態：全部未經同儕審核（unrefereed）**。Nature（2026-12-05）報導只係「拓撲學家剛剛開始睇」。
**先例**：同一 repo 於 2026-10-07 因一個**符號錯誤**撤回三篇（另修 14 篇），`history.md` 有記錄。
⟹ 本 M 全篇只當「未驗證外部聲稱」，**禁止作證據引用**（§六 禁區 P4）。

## 一、六篇命題（逐篇）

| # | 手稿 | 命題（原文可核部分） |
|:--|:--|:--|
| ① | `Exotic four-spheres detected by Khovanov homology`（177p，主文） | 構造同倫四維球 `X_i`，其中「**反向定向之平行環面成對、任意重數**」在 rational skein lasagna module 給出**線性獨立**類 ⟹ 該模組無限維；標準 `S⁴` 上「空曲面」已張成（一維）⟹ 兩者不微分同胚。**每一個 handle 分解都必須同時有 1-handle 與 3-handle**。挖去一個坐標球內部 ⟹ 得**怪異緊四維球**（exotic compact 4-ball），不能光滑嵌入標準 `S⁴` |
| ② | `The exact Yamabe invariant of an exotic four-sphere` | 存在光滑同倫四維球 `X`，`Y(X) = −8√2π`（精確），且**每一** conformal class 之 Yamabe 常數**嚴格小於** `−8√2π`。上界：非阿貝爾單極子度 `≠ 0 (mod 3)` ＋ holonomy 排除 `∫(R⁻)² > 128π²` 之等號；下界：構造在緊集上收斂到開曲面完備 Kähler–Einstein 度量之度量列 |
| ③ | `Polynomial monopole degrees and infinitely many exotic four-spheres` | `S⁴` 有**無窮多**兩兩不微分同胚之光滑化，且 `Y ≤ −8√2π`；單極子帶符號計數在連通和下**對重數呈多項式**；由一次非零計數即可推無窮性 |
| ④ | `A smoothly knotted two-sphere with infinite cyclic knot group` | 標準光滑 `S⁴` 中存在光滑 2-球 `K`：`π₁(S⁴∖int νK) ≅ ℤ`，拓撲上 ambient isotopic 於赤道，但**不圍出任何光滑嵌入之 3-球（B³）**。⟹ 推翻 2-knot 光滑 unknotting 猜想（Kirby 問題 1.55(A)）。沿 `K` 做手術得**怪異 `S¹×S³`**；開結補空間之萬有覆蓋 = **怪異 ℝ⁴** |
| ⑤ | `Gluing, sweep operators and skein width in dimension four` | 建立 framed Khovanov skein lasagna module 之**導出粘合論**。定理 6.9：若光滑同倫四維球**存在無 1-handle 之 handle 分解**，則其坐標 puncture `P*` 之未提升求值上同調 `H*(K_{P*}(e))` 只係 bidegree (0,0) 之真空線 |
| ⑥ | `The connected-sum monoid of smooth homotopy four-spheres` | 定向光滑同倫四維球之連通和么半群 `S`：含**自由循環子么半群**，且**不是有限生成**。單一球之連通和冪兩兩不微分同胚；無公共 index 之兩和亦不微分同胚（連定向都唔理都仍然分辨）。光滑四維 Schoenflies ⟺ `S` 之單位群平凡 |

## 二、"B³ 與 S⁴" 到底指什麼

三處，互相扣連，全部係同一件事的三種講法：

```
(1) 2-knot 版    K = S² ⊂ S⁴，π₁ 外部 ≅ ℤ ⟹ 拓撲上係赤道，但**唔圍出光滑 3-球 B³**
                 （B³ 者，∂B³ = K 之 spanning ball）⟹ 光滑 unknotting 假、光滑 Schoenflies 假
(2) 四維球版     挖去坐標球內部 ⟹ 怪異緊四維球（= S⁴ 之「一個球」之光滑化）不能光滑嵌入 S⁴
(3) 么半群版     S ≅ 緊四維球之光滑化（在邊界連通和下）之么半群；球係 unit ⟺ 挖孔後可光滑嵌入 S⁴
```

所以「B³」在此語境 **唔係** 三維球面 `S³`，而係 **S⁴ 內被 2-球圍住之 3-球**；「B³ 能否存在」等價於「該 4-流形係唔係標準球」。呢個係**維度四獨有**：維度 ≥5 有 Smale h-cobordism 定理，維度 3 有 Perelman，維度 1、2、3 冇怪異球。

## 三、Lean 覆蓋範圍（唔可以當全篇已驗）

| 項 | 事實 |
|:--|:--|
| Lean 檔覆蓋 | **只覆蓋「存在一個反例」**，而且用**另一條路線**（torus filling ＋ 單極子計數），不是①之 Khovanov 路線 |
| 未覆蓋 | ③之無窮族、②之精確 Yamabe、④、⑤、⑥ 全不在形式化範圍 |
| 執行狀態 | PR #7 原文：「**Lean and Comparator were not run as part of preparing this PR**」⟹ 發佈時**冇報告成功檢查過**；之後有第三方稱編譯通過（Nature 報導「其中一個構造似乎已被翻譯成 Lean 驗證」）|
| 結論 | 「Lean 通過」≠「六篇已驗」。只可寫「單一反例之存在性有一份未報告執行結果之形式檔」 |

## 四、為何這批結果在數學上重要（一句）

四維係唯一一個「拓撲 = 光滑」未定之維度，而且係**光滑結構最狂野**之維度（`ℝ⁴` 有不可數多光滑結構，其餘維度 `ℝⁿ` 只有一個）。①之機制係：曲面在同倫四維球中**同調類必為零**，故任何同調型不變量必盲；能分辨者只能係**局部關係（skein）所生之狀態和**。→ 呢一點係本 M 唯一有結構意義之轉移點（`docs/03` T2）。