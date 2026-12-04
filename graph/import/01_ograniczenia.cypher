// Ograniczenia unikatowości kluczy węzłów (przed importem danych)
CREATE CONSTRAINT item_id IF NOT EXISTS
FOR (i:Item) REQUIRE i.item_id IS UNIQUE;
CREATE CONSTRAINT boss_id IF NOT EXISTS
FOR (b:Boss) REQUIRE b.boss_id IS UNIQUE;
CREATE CONSTRAINT loc_id IF NOT EXISTS
FOR (l:Location) REQUIRE l.loc_id IS UNIQUE;
CREATE CONSTRAINT itemtype_name IF NOT EXISTS
FOR (t:ItemType) REQUIRE t.name IS UNIQUE;
CREATE CONSTRAINT damagetype_name IF NOT EXISTS
FOR (d:DamageType) REQUIRE d.name IS UNIQUE;
