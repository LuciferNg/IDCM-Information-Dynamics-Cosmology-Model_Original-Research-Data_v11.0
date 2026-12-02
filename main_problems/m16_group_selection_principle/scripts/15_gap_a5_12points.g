# scripts/15_gap_a5_12points.g — NA-5 所需群論事實（A₅ 之 1 維表示、12 點軌道、配對軌道）
# 註：本機 GAP 未綁 ARGV；stdout 關換行以免解析斷行。
SetPrintFormattingStatus("*stdout*", false);

A5 := AlternatingGroup(5);;

# ── 1 維表示：perfect ⟹ |G:G'| = 1 ⟹ 只有平凡 1 維特徵標
Print("# NA5_PERFECT ", IsPerfect(A5), "\n");
Print("# NA5_INDEX_DERIVED ", Index(A5, DerivedSubgroup(A5)), "\n");
Print("# NA5_DEGREES ", CharacterDegrees(A5), "\n");
lin := Sum(Filtered(CharacterDegrees(A5), r -> r[1] = 1), r -> r[2]);
Print("# NA5_NLINEAR ", lin, "\n");

# ── 12 點傳遞作用 = A₅ 在二十面體 12 頂點上（頂點穩定子 = C₅）
H := Subgroup(A5, [ (1,2,3,4,5) ]);;
Print("# NA5_H_ORDER ", Size(H), "\n");
Print("# NA5_INDEX_H ", Index(A5, H), "\n");
act := Image(ActionHomomorphism(A5, RightCosets(A5, H), OnRight));;
Print("# NA5_ACTION_DEGREE ", LargestMovedPoint(act), " ", NrMovedPoints(act), "\n");
Print("# NA5_ACTION_ORDER ", Size(act), "\n");

# ── 配對軌道（真空之間嘅壁型 = 無序對在 A₅ 下之軌道）
pairs := Combinations([1..12], 2);;
Print("# NA5_NPAIRS ", Length(pairs), "\n");
orbs := OrbitsDomain(act, pairs, OnSets);;
Print("# NA5_NPAIR_ORBITS ", Length(orbs), "\n");
sizes := List(orbs, Length);;
Sort(sizes);
Print("# NA5_PAIR_ORBIT_SIZES ", sizes, "\n");

# ── 逐軌道之一個代表（供人工核距離類）
for i in [1..Length(orbs)] do
  Print("# NA5_ORBIT ", i, " size=", Length(orbs[i]), " rep=", orbs[i][1], "\n");
od;

Print("# DONE\n");
QUIT;