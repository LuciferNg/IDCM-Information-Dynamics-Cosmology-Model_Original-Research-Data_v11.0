# M51 R12 判據（Z1–Z7）—— 受 M52 回執觸發之重算；★ 產物為後驗補寫

> ★ **時序誠實聲明（P9 後驗容許）**：判據 Z1–Z7 係先寫入 `scripts/11_r12_m52_absorption.py`
> 並實際執行三次（run1 13/14、run2 13/15、run3 crash）之後，才落成此文檔。
> 判據**內容未因結果修改**；兩次 FAIL 皆為【預期值錯】而非數據錯，原樣凍結（見 §三）。
> 依據：三 run 之 FAIR 凍結產物 `data|logs/11_r12_m52_absorption.run{1,2,3}_FROZEN.*`。

---

## §一 觸發

`register.py status --pid M51` 之 incoming：**M52 於 2026-12-14T01:18:52 回執**（v11→v11），
其 `docs/02_r1_result.md` §一④ 機證：

```text
M50 R42 之三重軸【不】復現：本輪秩 = 2（非 3）、零化子 7（非 6）。
成因：M50 之 texture 取 φ 之約定係 φ → R5ᵀφ，但 fixed_space 用 fix(R5)
     ⟹ 佢所用 (1,0,1,1,0) 唔係自己算子空間之對稱軸。改用 fix(R5ᵀ) 後 M50 自己機具亦給秩 2。
```

⟹ 本記錄 R1／R5／R10 之 `tex3()` **建於 M50 R42 之關係上**（含 `Y33 = Y11` 單項），
故其具體數字須以修正空間重算（八步協定 ⑥）。

## §二 判據（Z1–Z7，凍結）

```text
Z1 修正 v₃ 空間 T3c（由 M52 docs/04 §三 之關係建）秩 = 2
Z2 v₅ 自建參數化秩 = 2 且恆有 Y33 = Y11、Y23 = Y12（與 M52 R1 ③ 一致）
Z3 T3c／T5 之非封閉性重驗：Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u 皆 ∉ 空間
Z4 固定點條件（5 條件／4 參數）Jacobian 秩；封閉點集維數
Z5 非交換性（T-M51c 之兩難）於修正基重驗
Z6 比例性 ⟹ CKM = 1（基無關）；修正基獨立元素之混合；退化軌跡
Z7 old → new 對照表
```

## §三 三次凍結（原樣保留）

```text
run1 data|logs …run1_FROZEN：13/14 PASS
     FAIL = Z4.a（預期 rank ≥ 4；實測 3）
     ⟹ 預期值錯：修正基 4 參數下 rank 3 ⟹ 解集 1 維，與舊基（5／6 ⟹ 1 維）同一結論
run2 data|logs …run2_FROZEN：13/15 PASS
     FAIL = Z6.b（斷言判別式恆等於 0；實為 6 次齊次式，非恆零）
          = Z6.c（以 sympy eigenvals 判重根；Cardano 形式掩蓋相等 ⟹ 誤判）
     ⟹ 兩處皆係【判據寫錯】：正解係「退化軌跡 = 有限方向集」，須用判別式在具體方向取值判
run3 logs …run3_FROZEN：崩潰（NameError: vus）—— 純代碼錯，無數據產出
```

## §四 正典

`logs/11_r12_m52_absorption.txt` ＝ **15/15 PASS**（run4，正典）。
