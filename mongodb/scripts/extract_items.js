// Jednorazowa ekstrakcja: Souls_API/src/database/seeds/items.js -> raw/souls_items_raw.json
// Uzycie (opcjonalne, plik wynikowy jest juz w repo):
//   node scripts/extract_items.js <sciezka_do_items.js> <wyjscie.json>
const fs = require("fs");
const [src, out] = process.argv.slice(2);
const s = fs.readFileSync(src, "utf8");
const end = s.indexOf("const loadAndSaveData");
const code = s.slice(0, end).split("\n")
  .filter(l => !/^import |createConnection|dotenv/.test(l)).join("\n");
const items = new Function(code + "; return items;")();
fs.writeFileSync(out, JSON.stringify(items, null, 1));
console.log("items:", items.length);
