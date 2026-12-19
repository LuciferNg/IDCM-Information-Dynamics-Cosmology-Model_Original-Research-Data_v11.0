# M52 R30 結果 — MA2／MA3 封閉：通道圖像完整化 ＋ 更強規則（逐通道上界）

> `scripts/35_r30_channels_complete.py` → **10 PASS / 0 FAIL**
> 日誌 `logs/35_r30_channels_complete.txt`｜數據 `data/35_r30_channels_complete.json`
> 輔助探針：`scripts/probe_sym2_rep.py`、`probe_1channel_image.py`、`probe_image_ratio.py`（皆 NO_DATA）
> 首跑 `run1_FROZEN`（跨步投影維數錯配 ＋ U6 假設被否證）

---

## §一 判詞（四句）

```text
① ★ MA2 封閉：Majorana（Sym²3）之通道分裂已可量測 —— 用入射矩陣 B（9×6，G = BᵀB = diag(1,1,1,2,2,2)）
   把 6×6 投影算符共軛入 9 槽：P9_r = B P6_r G⁻¹ Bᵀ（Σ_r P9_r = 對稱化算符 Π，非 I）
   ⟹ 1-通道與 5-通道於兩軸【各給 1 維】⟹ 總 2 維（與 R25 相符）
② ★ MA3：同 rep 之 5-通道於【一般點達滿 2 維】，於兩軸只 1 維
   ⟹ 少咗嘅一維係【軸專屬】（C_k 固定點效應），非結構性缺損
③ ★★ 更強之逐通道規則（R27 只界住總和）：
      某通道之圖像維數 ≤ min( n_r , mult(平凡 | V_r|C_k) )
   12 個已測格全中（cross 5-環：4-通道 0、5-通道 1；cross 3-環：1、1；同 rep 兩軸：1、1；Majorana 兩軸：1、1）
④ ★ 同 rep 1-通道之圖像 = 【對偶不變形式 B⁻¹】（∝ I − J/5），並非 B 本身
   —— 我原本猜「∝ B」，被數據否證；真相係對偶形式（B = 48I + 24J、B⁻¹ ∝ I − J/5）
```

## §二 逐通道圖像維數表（m = 2）

| 扇區 | 軸／點 | 通道 | 維數 | min(n_r, mult) |
|:--|:--|:--|:--:|:--:|
| cross | 5-環 | 4 | **0** | min(1,0) = 0 ✓ |
| cross | 5-環 | 5 | 1 | min(2,1) = 1 ✓ |
| cross | 3-環 | 4 | 1 | min(1,2) = 1 ✓ |
| cross | 3-環 | 5 | 1 | min(2,1) = 1 ✓ |
| 同 rep | 兩軸 | 1 | 1 | min(1,1) = 1 ✓ |
| 同 rep | 兩軸 | 5 | 1 | min(2,1) = 1 ✓ |
| 同 rep | **一般點** | 5 | **2** | （軸外無 C_k 限制） |
| Majorana | 兩軸 | 1 | 1 | ✓ |
| Majorana | 兩軸 | 5 | 1 | ✓ |

```text
★ 一般點之 5-通道 = 2（滿）⟹ 軸上之 1 係真塌縮，唔係維數本來就少。
★ Majorana 與同 rep 於軸上之逐通道維數完全相同 ⟹ R24「同 rep ≡ Majorana」之通道層解釋。
```

## §三 逐閘

```text
R0   機具重現                                                             PASS
U0   入射矩陣 G = BᵀB = diag(1,1,1,2,2,2)                                PASS
U0b  Sym²3 之 6×6 表示為同態（60 對）＋ 1/5 投影秩 1/5、和為 I              PASS
U1   ★ 9 槽投影自冪、和 = 對稱化算符 Π（秩 1／5）                          PASS
U2   ★★ MA2：Majorana 兩軸逐通道 (1,1) ⟹ 總 2（與 R25 相符）               PASS
U3   ★ MA3：同 rep 5-通道 一般點 2、軸上 1 ⟹ 軸專屬塌縮                    PASS
U4   ★★ 逐通道上界 min(n_r, mult) 於 12 格全中                            PASS
U5   總和復現 R25（cross 1/2；同 rep 2/2；Majorana 2/2）                  PASS
U6a  B 於 mod p 可逆                                                      PASS
U6   ★★ 1-通道圖像 ∝ B⁻¹（且不 ∝ B）                                     PASS
```

## §四 意義

```text
① R27 之定理（channel 被禁 ⟺ V_r|C_k 無平凡表示）現有【逐通道定量版】：
   圖像維數 = min(n_r, mult) 於所有已測格成立 ⟹ 通道圖像完全由（通道數, 限制重數）決定
② 同 rep 圖像 2 < 上界 3 之謎（N-2）已解：1-通道給 1 維（= B⁻¹ 方向）、5-通道於軸上塌至 1 維
③ 1-通道之圖像係【對偶形式】而非形式本身 —— 呢個係新結構事實：
   Yukawa 矩陣之指標一上一下 ⟹ singlet 收縮自然產生 B⁻¹
```

## §五 執行史（誠實標記）

```text
run1（logs/35…run1_FROZEN.txt）：Sym²3 之 6×6 投影誤用 3×3 表示 ⟹ ValueError（維數 3 vs 6）。
  另：U6 原假設「圖像 ∝ B」經三次探針（probe_sym2_rep / probe_1channel_image / probe_image_ratio）
  證實【錯】—— 真相係 ∝ B⁻¹（b/a = −1/5 = 800000007，而 B 之 b/a = 1/2）。
run2：改正 6×6 表示（讀取 R E Rᵀ 之 (c,d) 元素；Gram 係數恰好相消）→ 10 PASS / 0 FAIL。
```

## §六 邊界

```text
① 逐通道規則只於 m = 2 之 3 個扇區、2 條軸 ＋ 1 個一般點機核（12 格）；m ≥ 3 未逐通道測
② 「一般點」取 v = (1,2,3,5,7)（單點）；未掃描全空間以確認「一般點恆 2 維」
③ U4 之 n_r 由融合律讀出（cross：4→1、5→2；同 rep：1→1、5→2；Majorana：1→1、5→2）
```
