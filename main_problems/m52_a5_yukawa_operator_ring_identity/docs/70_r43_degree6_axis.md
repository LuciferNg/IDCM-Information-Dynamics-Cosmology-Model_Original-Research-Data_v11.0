# R43（MA4 ＋ MA7③）— degree 無關性推至 m = 6；秩律於 degree 6 成立

> `scripts/48_r43_degree6.py` → **3 PASS / 0 FAIL（EXIT=0）**
> 日誌 `logs/48_r43_degree6.txt`｜數據 `data/48_r43_degree6.json`
> 凍結史：`run1_FROZEN`（`cv()` 誤用於 int）、`run2_FROZEN`（同一錯未真套用）、
>         `run3_FROZEN`（★ 形式錯：kron-不變 ＋ A5Mᵀ 得圖像 3，與 R25 之 1 矛盾）

---

## §一 ★ 形式之更正（本輪最重要之方法事實）

```text
✗ kron-不變形式：K = ρa(g) ⊗ ρb(g) ⊗ A5M(g)，求 (K − I)x = 0 之 +1 特徵空間
  —— 配 A5Mᵀ 時 m=2 之圖像維數 = 3（與 R25／R27 之 1 矛盾）⟹ 不可用
✓ 等變形式（權威）：Y(g·ψ_s) = ρa(g) Y(ψ_s) ρb(g)⁻¹，逐單項式逐 g 立方程
  —— m=2,3,4,5,6 之圖像維數皆 = 1 ✓（與 R25 一致）
⟹ 二者【不等價】；docs/63 之「維數與秩慣例無關」只對【等變族】成立
★ 成本：等變形式對兩個生成元 (1,15) 立方程（不變性對生成集成立 ⟹ 對全群成立），
  列數 = 2·nm·9（m=6 時 3,780）而非 60·nm·9（113,400）
```

## §二 MA4：degree 無關性 → m = 6

```text
cross-rep × 五重軸（等變構造）：
   m    空間維數   圖像維數   圖像子空間（rref 典範形）
   2      3          1        基準
   3      6          1        與基準【完全相同】
   4     12          1        同
   5     20          1        同
   6     34          1        同          ★ R25 只至 m=5
⟹ ★★ 軸圖像子空間於 m = 2..6 恆定 ⟹ 強制簡併紋理與 degree 無關（推至 m = 6）
空間維數 3, 6, 12, 20, 34 —— 與 R28/R41 之閉式（2n²+n at n=1 給 3；m 階則 34）一致
```

## §三 MA7③：秩律於 degree 6

```text
Sym⁶(5-plet) 之通道重數（機核）：{1:7, 3:8, 3′:8, 4:15, 5:19}
秩律（docs/62）預言：same = min(6,1+μ₅)+min(3,μ₃) = 6+3 = 9
                    cross = min(9, μ₄+μ₅)      = 9
機核（一般點 (3,5,7,11,13)，模 p）：same 9、cross 9 ⟹ 全中
⟹ ★ 秩律【係 degree-aware】（用 Sym^m 之通道重數，而非固定在 degree 2）
⟹ cross 於 m=6 飽和 9 ⟹ 該階零紋理關係
```

## §四 判詞

```text
① MA4 收窄：degree 無關性已機核至 m = 6（原只 m ≤ 5）
② MA7③ 部分完成：秩律在 degree 6 成立；degree ≥ 3 之【一般秩】行為與 degree 2 同形
③ 殘留：m ≥ 7 之 degree 無關性（空間維數 55，成本可接受）；degree ≥ 3 之【逐通道】分解
```

## §五 執行史（三次崩潰，全留痕）

```text
run1：AttributeError: 'int' object has no attribute 'a'（VGEN 對 int 呼叫 cv）
run2：同一錯 —— 我第一版 patch 落在一條被 Hermes 拒收之命令內，實際未套用
      ⟹ 教訓：patch 後必須 grep 驗證，唔可以靠「已印 patched」當成功
run3：Z 形式錯（見 §一），m=2 圖像 3 ≠ 1 ⟹ 即時判形式不可用，改等變形式
另：一次 kill 循環自我命中（exit −9）—— 紅線 28 老陷阱再犯
```
