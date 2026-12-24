# M50 第七十六輪（R72）— 審計時序修正：58 排除自身 run 檔（消除「差一輪」永久漂移）

> 病灶（已見 docs/134–136 各輪 audit）：`audit_m50.py --compare-dir` 每隔輪都報 `58_drift_and_link_audit.py` mismatch，
> 且係「跑一次好、下一輪又出現」之循環。本輪定位並修好。

## §一 根因

```
58 之「證據聯集」corpus 原為 data/* + logs/*.txt（glob 全收）
而審計每輪新增 logs/audit_8step_run*.txt ⟹ 每輪多一份新證據檔
⟹ 58 之輸出（引用總數、浮點數個數等）隨審計輪數變動
⟹ data/58 與「審計前所拍 base」之差 = 恰好一輪 ⟹ audit 永遠報 mismatch（但非真漂移）
```

## §二 修正（scripts/58）

```
corpus 之 logs 部分改為排除 audit_8step_run*.txt：
  [p for p in glob.glob("logs/*.txt") if "audit_8step_run" not in os.path.basename(p)]
（審計輸出係【審計自身之產物】，不是被審計之證據來源 ⟹ 不入 corpus 才正確）
前置備份：~/backups/m50_prepatch/58_drift_and_link_audit.py.20261224T112955Z.bak
          md5 = cc918552ce8663aebf5c85e48a77bf9a（與修改前腳本同）
```

## §三 驗證（三跑）

```
run55（58 重跑後）：mismatch ['58']      ← 一次性，因 58 輸出已變（預期）
run56            ：mismatch []           ★
run57（再新增一輪審計 log，58 未重跑）：mismatch []   ★★ 證明不再漂移
水位不變：716 checks = 715P + 1F（03 Z1）｜58 引用 488、斷鏈 0｜61 7/7（C6 Δ0）
58 之證據聯集現為 158 檔／588,658 字元（排除 run 檔後）
```

## §四 殘留

```
RW1 ✅ 結（審計時序）
ZW1 🟡 續（條目級關係基註）
ZB1 🟡 跨 O（flavour parity 來源 → M57）
```

## §五 邊界

```
只改一支腳本（58）之 corpus 收檔範圍；未改任何判斷邏輯、門檻、數據
74／77 等高精度數字比對之結果不變（其數值來源不在 audit run 檔內）
```