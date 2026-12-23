# R48（MA4 完結）— 軸圖像子空間之 degree 無關性推到 m = 7

> `scripts/53_r48_m7_axis.py` → **6 PASS / 0 FAIL（EXIT=0；~11 分鐘／扇區）**
> 日誌 `logs/53_r48_m7_axis.txt`｜數據 `data/53_r48_m7_axis.json`

---

## §一 目的

```text
R43 證 m = 2..6 之軸圖像子空間跨 m 完全相同（canonical rref 逐字相同）
MA4：再推一級 —— m = 7（n = 1）：nm = 330 單項式、未知數 2970、約束 5940×2970
```

## §二 結果

| 扇區 | m = 2 空間 | m = 7 空間 | 圖像維數 m=2 | m=7 | 子空間 |
|:--|:--:|:--:|:--:|:--:|:--|
| cross/5 | 3 | **52** | 1 | **1** | **逐字相同（canonical rref）** |
| same/5 | 3 | **52** | 2 | **2** | **逐字相同** |

```text
Z1 ✓ 空間維數 m=7 = 52（R41 閉式 n=1, m=7）
Z2 ✓ 圖像子空間與 m=2 【逐字相同】（非只維數同）
Z3 ✓ 圖像維數無 degree 依賴
```

## §三 判詞

```text
MA4 完結：degree 無關性 m = 2..7（cross 與 same 兩扇區，7 個度數）
⟹ 「軸紋理只依賴穩定子結構、與 degree 無關」在 m ≤ 7 範圍內機核成立
殘留：m ≥ 8（未知數 9·C(12,8)=4455；成本 ~30 分鐘／扇區）
```

## §四 成本記錄（供下輪估時）

```text
m=7：建立約束 229–231 s；nullspace + image 641–656 s ⟹ 約 11 min／扇區
```

## §六 審計 A7 FAIL 與修正（留痕）

```text
proc_b65c14fef31a：A1–A6、A8–A12 全 PASS；A7 FAIL（53_r48_m7_axis）
根因：日誌含 wall-clock 計時字串（'built … (229.0s)'）⟹ 重跑不可能逐 byte 相同
修正：把計時由 lg() 輸出移除（成本記錄只留在本檔 §四）；data 亦不再寫 seconds
留痕：logs/20_audit_verify.runA7FAIL_FROZEN.txt
⟹ 需重跑腳本（~22 min）＋ 重跑正典審計（~25 min）
```
