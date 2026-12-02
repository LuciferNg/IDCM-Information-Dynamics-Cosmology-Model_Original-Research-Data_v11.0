# scripts/14_gap_m3_uniqueness.g — 機器核 M3（docs/22）之非枚舉五步證明所需事實
# 只印事實，不作判定；判詞在 scripts/14_m3_non_enumerative_uniqueness.py
# 註：本機 GAP 未綁 ARGV，路徑一律寫死。

SetPrintFormattingStatus("*stdout*", false);

Print("# === A：階 60 之 13 群，逐群 #linear 與 |G:G'| ===\n");
gs := AllSmallGroups(60);
Print("# M3_ORDER60_COUNT ", Length(gs), "\n");
for i in [1..Length(gs)] do
  G := gs[i];
  d := CharacterDegrees(G);
  nlin := 0;
  for r in d do
    if r[1] = 1 then nlin := nlin + r[2]; fi;
  od;
  Print("# M3_G60 ", i, " ", d, " linear=", nlin,
        " index=", Index(G, DerivedSubgroup(G)),
        " solvable=", IsSolvable(G), "\n");
od;

Print("# === B：階 30 與 42（<60 且含 3 個相異質因子者）===\n");
for n in [30, 42] do
  hs := AllSmallGroups(n);
  Print("# M3_ORDER", n, "_COUNT ", Length(hs), "\n");
  for H in hs do
    ns := NormalSubgroups(H);
    nontriv := 0;
    for N in ns do
      if Size(N) > 1 and Size(N) < Size(H) then nontriv := nontriv + 1; fi;
    od;
    Print("# M3_G", n, " id=", IdGroup(H), " solvable=", IsSolvable(H),
          " nontrivial_normal=", nontriv, " degrees=", CharacterDegrees(H), "\n");
  od;
od;

Print("# === C：階 ≤ 60 之非阿貝爾單群 ===\n");
cnt := 0;
for n in [1..60] do
  for G in AllSmallGroups(n) do
    if IsSimple(G) and not IsAbelian(G) then
      cnt := cnt + 1;
      Print("# M3_SIMPLE_NA ", cnt, " order=", n, " id=", IdGroup(G),
            " degrees=", CharacterDegrees(G), "\n");
    fi;
  od;
od;
Print("# M3_SIMPLE_NA_COUNT ", cnt, "\n");

Print("# === D：A5 之字符次數（權威讀出）===\n");
A5 := SmallGroup(60, 5);
Print("# M3_A5_DEGREES ", CharacterDegrees(A5), "\n");
Print("# M3_A5_LINEAR ", Sum(Filtered(CharacterDegrees(A5), r -> r[1] = 1), r -> r[2]), "\n");
Print("# DONE\n");
QUIT;