# M66 docs/25 — 高 z 星系光譜單調化？／>135 億光年有冇大量第一星族星系（2026-12 文獻核）

> 2026-12-31｜觸發：調律者問「現階段最新數據是否支持距離越遠星系光譜越單調（第三星族時期）？
> 或者 >135 億光年發現大量第一星族星系？」
> 資料：JWST/ALMA 2024–2026 文獻（web 核實；非本 M 計算）＋ 本 M `data/external/jwst_highz/`

## §一 事實核（截至 2026-12）

```text
【z>14 光譜確認星系：只有 3 個】
  JADES-GS-z14-0：z=14.18（ALMA [OIII]88 6.6σ → 14.1793±0.0007；NIRSpec 14.32）
  JADES-GS-z14-1（z≈14）
  MoM-z14：z=14.44±0.02（NIRSpec prism；280 Myr after BB in ΛCDM 語言）
  JADES DR5（arXiv:2601.15959）：z_phot>14 候選 19 個、光譜確認 3 個
  VENUS 透鏡場（arXiv:2612.02562）：z_phot=14.9 候選 1 個
  ⟹ 「>135 億光年（lookback ~13.5 Gyr ⟺ z≈14）」只有 3 個確認，唔係「大量」
  （註：若「135 億光年」指 comoving 13.5 Gly ≈ 4.14 Gpc ⟺ z≈1.4 —— 嗰度係大量正常星系，
    但唔屬「最早期」）

【高 z 星系「唔單調簡單」——已有金屬】
  JADES-GS-z14-0：ALMA [OIII]88 + MIRI → Z ≈ 0.05–0.2 Z⊙（Carniani/Schouws 2025）；
     ultra-deep MIRI 51 hr（arXiv:2512.19695）：[OIII] 14σ、Hα 4σ ⟹ strong-line
     12+log(O/H)=7.5±0.2（≈6% Z⊙）；photoion 模型可到 ≈60% Z⊙；C/O=−0.4±0.2
  MoM-z14：五條 UV 線 ≈3σ（N IV]、C IV、He II+O III]、N III]、C III]）；
     低金屬（<10% Z⊙）但 N/O 超太陽、C/O 低、N/C 高（arXiv:2505.11263）
  ⟹ 兩粒 z≈14 星系都已含 C/N/O ⟹ 「越遠越單調（只剩第三星族）」唔獲支持

【第三星族（Pop III）證據：只有間接、一個團塊級別】
  GN-z11 旁 HeII λ1640 發射體「Hebe」（z=10.6，距 GN-z11 3 pkpc）：
     MNRAS 2026-12-03（stag2336）：HeII 確認、EW>20 Å、**無金屬線** ⟹ Pop III 最合理
     A&A 2026-12（GA-NIFS+JADES）：pristine gas，12+log(O/H)<7.0（Z_gas<0.02 Z⊙），EW0(Hγ)>350 Å
  ⟹ 係「局部無金屬雲／Pop III 候選」，唔係「整個時代只有第三星族」
```

## §二 判

```text
① 「距離越遠 ⟹ 光譜越單調 ⟹ 宇宙只存在第三星族時期」：**不成立**
   （z≈14 星系已金屬增豐；Pop III 只係局部雲／小團塊，非時代）
② 「>135 億光年（lookback）發現大量第一星族星系」：**唔成立為「大量」**
   （只有 3 個光譜確認；而佢哋係「已增豐」低金屬，唔係太陽級 Pop I）
   但：如果只問「最遠星系是否已含金屬」→ 係（Z ≈ 6–20% Z⊙ 量級，C/O 有量度）
③ 樣本量：z>14 只有 3 個 ⟹ 任何「單調」統計主張都未有統計基礎
```

## §三 與 M66 之關係

```text
IDCM：z_max = 17（ℓ_Nyq = log₄18），z=14.44 ⟹ ℓ = log₄(15.44) = 1.974
  ⟹ 已近 IDCM 邊界（z_max=17）—— 但「280 Myr after BB」係 ΛCDM 語言，IDCM 無熱歷史（T4 🔴）
本 M 不依賴上述文獻；只作外部一致性注記
```
