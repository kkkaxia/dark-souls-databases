// P13 (W6) – najkrótsza ścieżka między przedmiotami Chaos Flame Ember i Sunlight Medal
MATCH p = shortestPath((:Item {name: "Chaos Flame Ember"})
          -[:FOUND_IN|DROPS|GUARDS*..10]-(:Item {name: "Sunlight Medal"}))
RETURN length(p) AS dlugosc, [n IN nodes(p) | n.name] AS wezly
