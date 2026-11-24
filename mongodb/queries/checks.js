// Kontrole liczby dokumentow i integralnosci powiazan. Uruchom:
//   docker exec mongodb mongosh --quiet /data/queries/checks.js
db = db.getSiblingDB("darksouls_db");
let fails = 0;
function check(name, ok, info) { print((ok ? "[OK]   " : "[FAIL] ") + name + (info !== undefined ? "  -> " + info : "")); if (!ok) fails++; }

const items = db.items.find().toArray(), bosses = db.bosses.find().toArray(), locs = db.locations.find().toArray();
const itemIds = new Set(items.map(d => d._id)), bossIds = new Set(bosses.map(d => d._id)), locIds = new Set(locs.map(d => d._id));

check("items >= 100 (wymog zadania)", items.length >= 100, items.length);
check("items == 137", items.length === 137, items.length);
check("bosses == 26", bosses.length === 26, bosses.length);
check("locations == 22", locs.length === 22, locs.length);
check("unikalne _id (items/bosses/locations)", itemIds.size === items.length && bossIds.size === bosses.length && locIds.size === locs.length);

let bad = [];
items.forEach(i => i.location_ids.forEach(l => { if (!locIds.has(l)) bad.push(i._id + "->" + l); }));
check("items.location_ids wskazuja istniejace lokacje", bad.length === 0, bad.length + " bledow");
bad = [];
items.forEach(i => i.dropped_by.forEach(b => { if (!bossIds.has(b)) bad.push(i._id + "->" + b); }));
check("items.dropped_by wskazuja istniejacych bossow", bad.length === 0, bad.length + " bledow");
bad = [];
bosses.forEach(b => { if (!locIds.has(b.location_id)) bad.push(b._id); });
check("bosses.location_id wskazuje istniejaca lokacje", bad.length === 0, bad.length + " bledow");
bad = []; let refs = 0, nulls = 0;
bosses.forEach(b => b.rewards.drops.forEach(g => g.items.forEach(e => {
  if (e.item_id === null) nulls++; else { refs++; if (!itemIds.has(e.item_id)) bad.push(b._id + "->" + e.item_id); }
})));
check("bosses.rewards.drops[].items[].item_id (nie-null) wskazuja istniejace items", bad.length === 0, refs + " odwolan, " + bad.length + " bledow");
print("       nagrody bez odpowiednika w items (item_id = null, zostaja jako sam tekst): " + nulls);
bad = [];
locs.forEach(l => { l.boss_ids.forEach(b => { if (!bossIds.has(b)) bad.push(l._id + "->" + b); });
                    l.item_ids.forEach(i => { if (!itemIds.has(i)) bad.push(l._id + "->" + i); }); });
check("locations.boss_ids / item_ids wskazuja istniejace dokumenty", bad.length === 0, bad.length + " bledow");
bad = [];
bosses.forEach(b => { const l = locs.find(x => x._id === b.location_id); if (!l || !l.boss_ids.includes(b._id)) bad.push(b._id); });
check("spojnosc dwustronna boss <-> lokacja", bad.length === 0, bad.length + " bledow");
bad = [];
items.forEach(i => i.dropped_by.forEach(bid => {
  const b = bosses.find(x => x._id === bid);
  const has = b.rewards.drops.some(g => g.items.some(e => e.item_id === i._id));
  if (!has) bad.push(i._id + "<-" + bid);
}));
check("spojnosc dwustronna item.dropped_by <-> boss.rewards", bad.length === 0, bad.length + " bledow");
print(fails === 0 ? "\nWSZYSTKIE KONTROLE OK" : "\nBLEDOW: " + fails);
