// Import węzłów z plików CSV (katalog data = /var/lib/neo4j/import w kontenerze)
// węzły słownikowe: typy przedmiotów i rodzaje obrażeń
LOAD CSV WITH HEADERS FROM "file:///wezly_itemtype.csv" AS row
MERGE (:ItemType {name: row.name});
LOAD CSV WITH HEADERS FROM "file:///wezly_damagetype.csv" AS row
MERGE (:DamageType {name: row.name});
// przedmioty – typ zapisuje relacja OF_TYPE, kolumny type nie importuje się
LOAD CSV WITH HEADERS FROM "file:///wezly_item.csv" AS row
MERGE (i:Item {item_id: row.item_id})
SET i.name = row.name,
    i.summary = CASE row.summary WHEN "" THEN null ELSE row.summary END;
// lokacje
LOAD CSV WITH HEADERS FROM "file:///wezly_location.csv" AS row
MERGE (l:Location {loc_id: row.loc_id})
SET l.name = row.name, l.has_dlc_boss = toBoolean(row.has_dlc_boss);
// bossowie – liczby i flagi z tekstu CSV, puste pola jako null
LOAD CSV WITH HEADERS FROM "file:///wezly_boss.csv" AS row
MERGE (b:Boss {boss_id: row.boss_id})
SET b.name = row.name, b.kind = row.kind,
    b.is_optional = toBoolean(row.is_optional),
    b.is_dlc = toBoolean(row.is_dlc),
    b.souls_ng = toInteger(row.souls_ng),
    b.souls_ng_plus = toInteger(row.souls_ng_plus),
    b.souls_ng_plus_2 = toInteger(row.souls_ng_plus_2),
    b.hp_ng_max = toInteger(row.hp_ng_max),
    b.enemies = toInteger(row.enemies),
    b.attacks = toInteger(row.attacks);
