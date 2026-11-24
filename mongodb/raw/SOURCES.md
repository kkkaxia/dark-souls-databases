# Źródła danych i licencje (Dark Souls 1)

Stan sprawdzenia: 2026-11-24. Repozytoria sklonowano i przeanalizowano lokalnie.

## 1. Bossowie – `raw/bossData.json` (26 rekordów, w tym 4 z DLC)
- Strona źródła: https://github.com/danielpmonteyro/soulsborne
- Plik: `dark-souls-1/bossData.json`
- Bezpośrednio (raw): https://raw.githubusercontent.com/danielpmonteyro/soulsborne/main/dark-souls-1/bossData.json
- Licencja: README repozytorium deklaruje **MIT** (z zastrzeżeniem poszanowania praw FromSoftware).
  W repozytorium **nie ma osobnego pliku LICENSE** – w sprawozdaniu zaznaczyć, że licencja wynika z README.

## 2. Przedmioty – `raw/souls_items_raw.json` (138 rekordów → 137 po usunięciu duplikatu)
- Strona źródła: https://github.com/ThomasLincoln/Souls_API
- Plik: `src/database/seeds/items.js` (tablica `items` wyciągnięta skryptem `scripts/extract_items.js`)
- Licencja: **ISC** wg pola `license` w `package.json` (brak pliku LICENSE). Dotyczy kodu repozytorium.
- **Zastrzeżenie:** teksty i adresy obrazków pochodzą ze zwykłej wiki Dark Souls (adresy `static.wikia.nocookie.net`).
  Nie jest to niezależny, otwarty zbiór danych; licencja ISC nie przesądza o prawach do treści wiki.
  Dane użyte wyłącznie w celach dydaktycznych; w sprawozdaniu podać tę informację.

## Co jest danymi źródłowymi, a co pochodną
| Element | Pochodzenie |
|---|---|
| items: name, type, description_in_game, summary, image_url, availability, usage, notes | zbiór Souls_API (po czyszczeniu formatu, patrz `data/cleaning_report.json`) |
| bosses: wszystkie pola poza `location_id`, `rewards.drops[].items[].item_id` | zbiór soulsborne |
| locations: nazwy | unikalne wartości pola `location` bossów |
| `items.location_ids`, `locations.item_ids` | **pochodne**: dopasowanie nazw lokacji w tekście `availability` (heurystyka) |
| `items.dropped_by`, `rewards.drops[].items[].item_id` | **pochodne**: dopasowanie nazw nagród bossów do nazw przedmiotów |
| `attacks[].damage_types_normalized` | **pochodne**: ujednolicenie wielkości liter i nawiasów w `damage_type` |
| dane syntetyczne | **brak** – nie wygenerowano żadnych danych |

## Ograniczenia
- Brak NPC: nie znaleziono źródła z licencją, a wymyślanie postaci jest niedozwolone.
- Lokacje to tylko 22 miejsca, w których walczy się z bossami; inne obszary (np. Blighttown) są wspomniane w tekstach przedmiotów, ale nie mają dokumentu.
- Fakty z gry nie były weryfikowane niezależnie od zbiorów; sprawdzono spójność wewnętrzną (patrz `queries/checks.js`).
