# M52 殘留登記冊（權威清單）

> **定義處**：`scripts/34_residual_register.py`（閘 P1–P10；機器副本 `data/34_residual_register.json`）
> **本檔**：人手鏡像（逐項一行；P9 機核行數 = 28）
> 碼規則：**雙字母 ＋ 數字**（MA／MB／MC／MD）；舊碼 R-A…R-J 只作 legacy 對照，原文不改。

---

## §一 分類

| 類 | 數 | 含義 |
|:-:|:-:|:--|
| **MA** | 6 | 本 M 可推（活項；有 next ＋ 成本） |
| **MB** | 4 | 屬他主題／已發還（記 owner） |
| **MC** | 1 | 待外部文獻／數據 |
| **MD** | 17 | 已封（證明／判死／撤回／更正） |

```text
合計 28 項。MD 之中 closed 7、dead 1、retracted 1、corrected 2。MA2／MA3 已於 R30 封閉 ⟹ 併入 MD10／MD11，另立新 MA3（m ≥ 3 逐通道）。
```

## §二 逐項登記

| 碼 | 內容 | 類 | owner | 可核 evidence | 下一步 |
|:-:|:--|:-:|:--|:--|:--|
| **MA6** | 顯式矩陣重抽：cross×5-環 ✅ M′=(1,−φ²,1)ᵀ(1,φ⁻³,1)；其餘五格 2 維空間待定正規化 | MA | M52 | docs/65「W6/W7」 | 五格閉式（1 輪） |
| **MA1** | m ≥ 6 之顯式生成元（m=2..5 之六格已封） | MA | M52 | docs/58「生成性」；docs/52「子空間」 | 推至 m=6（~2 h） |
| **MA3** | 群論好奇：反對稱 3-通道於 C_k 固定點恆消失之成因（無物理後果） | MA | M52 | docs/60「群論好奇」 | 查 Λ²3⊗Sym^m5 之不變量於固定點（0.5 輪） |
| **MA4** | m ≥ 6 之軸圖像（degree 無關性延伸） | MA | M52 | docs/52「m = 6」 | 1890 未知數模算術（~2 h，記憶體為瓶頸） |
| **MA7** | m=5 之 n-diff 結構證明；m ≥ 9 閉式；degree ≥ 3 之秩 | MA | M52 | docs/66「n = 1..12」 | Λ⁵ 證分裂（1 輪） |
| **MA5** | 秩律之 n≥4／m≥5 機核（律已立，驗證點 8 個） | MA | M52 | docs/62「秩律」 | 模算術直算 (4,2)、(2,4) 等秩（1 輪） |
| **MB1** | 場內容 (N, n_s)：環內不可定 | MB | M50 | docs/54「未固定」 | 由 M50 定色／sector 數／5-plet 重數 |
| **MB2** | 表象空間未定（perm5 = 1⊕4 vs 5 維，Hom = 0） | MB | M50 | docs/42「表象空間」 | 由 M50 定；本 M 不再追 |
| **MB3** | flavon VEV 之方向（位能臨界集）無結構依據 | MB | M57 | docs/42「現無結構依據」 | 5-irrep 基下重做臨界集分析（M57） |
| **MB4** | C₅ 塌縮之結構預測待獨立檢驗 | MB | M53 | docs/53「V₄\|C₅」 | C₅ 方向皆塌縮、C₃ 則無；他主題獨立管線 |
| **MC1** | A₅ 紋理模型文獻是否已載 C₅ 軸塌縮（優先權） | MC | 外部文獻 | docs/53「特徵標定理」 | 文獻檢索；本 M 未做對比 |
| **MD1** | 兩 flavon 盲測窗：淹沒 ⟹ 判死 | MD | M52 | docs/48「判死」 | dead |
| **MD2** | 凝聚律 n ≥ 3 ⟹ 零關係（R10 ＋ R28 飽和） | MD | M52 | docs/55「6, 2, 0, 0」 | closed |
| **MD3** | 判別式（∃）vs 矩陣秩（∀）量詞裁決 | MD | M52 | docs/42「R-G 封閉」 | closed |
| **MD4** | 「恰一零質量」→「恰一非零 ＋ 兩零質量」 | MD | M52 | docs/41「更正丙」 | corrected |
| **MD5** | 「黃金有理」降級為觀察 | MD | M52 | docs/51「降級為觀察」 | corrected |
| **MD6** | 軸簡併機制：V₄\|C₅ 平凡重數 = 0 | MD | M52 | docs/53「平凡重數」 | closed |
| **MD7** | M₀ 黃金比閉式（秩 1、跡 3、degree 無關） | MD | M52 | docs/50「M₀」 | closed |
| **MD8** | 「錨值 5 = 夸克常數」撤回 | MD | M52 | docs/54「錨值 5」 | retracted |
| **MD9** | R-F：rank-3 格之精確非零行列式證書（部分） | MD | M52 | docs/46「行列式證書」 | closed（部分） |
| **MD10** | Majorana（Sym²3）之通道分裂（B 共軛入 9 槽） | MD | M52 | docs/57「MA2 封閉」 | closed |
| **MD11** | 同 rep 圖像 2 < 上界 3：1-通道給 B⁻¹、5-通道軸上塌至 1 | MD | M52 | docs/57「B⁻¹」 | closed |
| **MD12** | 六格顯式 ℚ(√5) 生成元於 m=2..5 成員性＋生成性（含新 C₁、C₂） | MD | M52 | docs/58「C₁」 | closed |
| **MD13** | 逐通道圖像 m=2,3,4：軸恆定／一般點增長（cross 3→6→9） | MD | M52 | docs/59「軸恆定」 | closed |
| **MD14** | 同 rep 3-通道圖像全為反對稱 ⟹ 對質量矩陣零貢獻（物理惰性） | MD | M52 | docs/60「反對稱」 | closed |
| **MD15** | 維數律（任意 degree）：dim(n,m) = Σ mult_r(Sym^m 5^n)，對 n 為 m 次多項式 | MD | M52 | docs/61「m 次多項式」 | closed |
| **MD16** | 兩模型否證：關係數 = 9−dim；逐通道維數可相加 | MD | M52 | docs/61「否證」 | closed |
| **MD17** | 秩律：同 rep = min(6,1+mult₅)+min(3,mult₃)；cross = min(9,mult₄+mult₅) | MD | M52 | docs/62「1 + mult_5(n,m)」 | closed |

## §三 舊碼對照（legacy，只向後適用，原文不改）

| 舊碼 | 新碼 | 舊碼 | 新碼 |
|:--|:--|:--|:--|
| R-A | MA1 | R-F | MD9 |
| — | MD10（Majorana 通道）／MD11（B⁻¹） |
| R-B | MD7 | R-G | MD3 |
| R-C | MD6 | R-H | MD6 |
| R-D | MD1 | R-I | MD7 |
| R-E | MD2 | R-J | MD6 |
| N-E | MB3 | — | — |

## §四 本 M 殘留之實際重量

```text
五個 MA 全部屬【延伸】而非【缺口】：
  MA1/MA4 = 同一件事之兩個 m 方向（顯式閉式 vs 更大 m）
  MA2/MA3 = 通道層之補完（定理已立，只差逐通道量測）
  MA5    = degree 方向之推廣（degree 2 已封）
⟹ 判詞（cross×5-環塌縮、M₀、degree 無關、凝聚律）【不依賴任何 MA】
```

## §五 執行史（誠實標記）

```text
run1：P1–P7、P9、P10 PASS；P8 FAIL —— 舊碼 R-F（精確行列式證書）未被映射。
      ⟹ 係【真發現】（清單漏項），非腳本錯；已補 MD9 並更新本文鏡像。
      ⚠ run1 之日誌被 run2 覆蓋（未另存），其判詞（P8 missing=['R-F']）記於此。
run2：★ 正典 10 PASS / 0 FAIL；JSON md5 = fc5a18c6d34ff033ae1758e353a84ddd。
```

## §六 閘之內容

```text
P1  五欄齊全、碼唯一
P2  碼格式 = 雙字母＋數字（禁單字母＋數字、禁點號）
P3  ★ 每個 evidence 指標【機核可解析】（檔案存在 ＋ 字串命中）
P4  分類計數 = MA5／MB4／MC1／MD9（合計 19）
P5  每個 MB 有 owner
P6  每個 MA 有 next ＋ 成本
P7  每個 MD 有 closed／dead／retracted／corrected
P8  ★ 舊碼 R-A..R-J 全部被映射（無漏）
P9  本文鏡像行數 = 登記項數（19/19）
P10 登記冊決定性（canonical JSON ＋ md5）
```

---

## §九 方法級禁區（2026-12-20 新增，違反即假結論）

```text
K1【禁】kron(ρa,ρb,action) 之 +1 特徵空間 ≠ 等變空間
        R43 機核：m=2 時 kron+A5Mᵀ 圖像維數 3，等變形式 1 ⟹ 二者不等價
        正解：Y(g·ψ_s) = ρa(g)Y(ψ_s)ρb(g)⁻¹ 逐單項式逐生成元立方程（或投影算子 Π）
K2【禁】以「矩陣 ∈ 對方圖像子空間」作跨記錄對賬（隨基共軛，非 basis-free）
        正解：只比環境維數、軸圖像維數、關係數
K3【記】monomial_rep 對 comp 係反同態 ⟹ 作用矩陣須用 A5Mᵀ（docs/63）
        M50 之 m50lib kron(R3,R3) 與此為同族陷阱（其 R63 已自更正）
```

---

## §十 基與對賬規則（2026-12-24，與 M50 R66 對齊）

```text
三層必須分開：
 (i)  對稱性（雙線性型 ψᵀYψ）  basis-free（SᵀYS 協變保對稱）
 (ii) 條目級關係 (Y₃₃=Y₁₁ 等)   basis-dependent  ⟹ 必須指明基
      我方基 = scripts/01 之 REPS 模型（非正交；R46 S3 已記對稱條件之基依賴）
      M50 基 = m50lib
 (iii) dim／rank／charpoly      basis-free
⟹ 跨記錄對賬只用 (i)(iii)；K2（成員性測試）仍禁
⟹ 第三軸型（2-元素固定軸，穩定子 V₄）之不變維數 = 3（R50 探針機核）
```
