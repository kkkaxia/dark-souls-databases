// P03 (W2) – nagrody za pokonanie pary Ornstein i Smough z warunkiem zdobycia
MATCH (b:Boss {name: "Dragon Slayer Ornstein & Executioner Smough"})
      -[r:DROPS]->(i:Item)
RETURN i.name AS nagroda, r.condition AS warunek
ORDER BY nagroda
