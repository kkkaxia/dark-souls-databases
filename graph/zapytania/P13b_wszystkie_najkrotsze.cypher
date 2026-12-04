// P13 (W6) – wszystkie najkrótsze ścieżki między tymi przedmiotami (widok Graph)
MATCH p = allShortestPaths((:Item {name: "Chaos Flame Ember"})
          -[:FOUND_IN|DROPS|GUARDS*..10]-(:Item {name: "Sunlight Medal"}))
RETURN p
