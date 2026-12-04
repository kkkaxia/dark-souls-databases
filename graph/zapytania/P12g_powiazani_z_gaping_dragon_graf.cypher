// P12 (W6) – ten sam wzorzec ścieżki zwracający ścieżki (widok Graph)
MATCH p = (g:Boss {name: "Gaping Dragon"})-[:DROPS]->(:Item)
          -[:FOUND_IN]->(:Location)<-[:GUARDS]-(b:Boss)
WHERE b <> g
RETURN p
