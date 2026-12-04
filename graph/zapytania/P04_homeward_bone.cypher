// P04 (W2) – bossowie, którzy upuszczają przedmiot Homeward Bone, z lokacją walki
MATCH (b:Boss)-[:DROPS]->(:Item {name: "Homeward Bone"}),
      (b)-[:GUARDS]->(l:Location)
RETURN b.name AS boss, l.name AS lokacja
ORDER BY boss
