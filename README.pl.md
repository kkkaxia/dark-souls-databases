<a id="readme-top"></a>

<p align="right"><a href="README.md">English</a> | <b>Polski</b></p>

<img src="docs/banner.png" alt="Baner z tytułem i grafem bossów, miejsc i przedmiotów z podświetloną ścieżką" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/dark-souls-databases/ci.yml?style=for-the-badge&label=tests&color=1e2648)](https://github.com/kkkaxia/dark-souls-databases/actions/workflows/ci.yml)
![MongoDB 8](https://img.shields.io/badge/mongodb-8-1e2648?style=for-the-badge)
![Neo4j 2026](https://img.shields.io/badge/neo4j-2026-1e2648?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/license-MIT-b5470f?style=for-the-badge)](LICENSE)

# Dark Souls w dwóch bazach danych

26 bossów, 22 miejsca i 137 przedmiotów zapisano jako dokumenty w MongoDB i jako graf w Neo4j. Obie bazy dostają te same dwanaście pytań w 1027
wariantach, a każdą odpowiedź porównuje się z trzecią, obliczoną w zwykłym Pythonie. Nie ma żadnych różnic.

[Strona z grafem](https://kkkaxia.github.io/dark-souls-databases/) | [Pytania](#pytania) | [Najdłuższa ścieżka](#najdłuższa-ścieżka) | [Znalezione błędy](#błędy-znalezione-przy-przepisywaniu) | [Uruchomienie](#uruchomienie)

<a href="https://kkkaxia.github.io/dark-souls-databases/"><img src="docs/page.gif" alt="Strona z grafem: po lewej wybiera się pytanie, a odpowiedź podświetla się w grafie" width="100%"></a>

## Pytania

Dwie liczby to długość zapytania w słowach. Na stronie każdego pytania są oba zapytania i odpowiedź.

| Pytanie | MongoDB | Neo4j |
|---|---|---|
| 1. [Jakie przedmioty można znaleźć w tym miejscu?](questions/01_items_of_a_place/README.md) | 25 | **20** |
| 2. [W których miejscach jest najwięcej przedmiotów?](questions/02_places_with_most_items/README.md) | **28** | 61 |
| 3. [Którzy przeciwnicy mają co najmniej 5000 punktów życia?](questions/03_strong_enemies/README.md) | **21** | 24 |
| 4. [Gdzie bossowie dają najwięcej dusz?](questions/04_souls_by_place/README.md) | **37** | 62 |
| 5. [Jakie rodzaje obrażeń zadają ataki?](questions/05_damage_types/README.md) | 29 | **27** |
| 6. [Ile jest przedmiotów każdego typu?](questions/06_items_by_type/README.md) | 19 | 19 |
| 7. [Którzy bossowie dają ten przedmiot?](questions/07_who_gives_an_item/README.md) | **20** | 26 |
| 8. [Wszystko o jednym bossie](questions/08_boss_card/README.md) | **9** | 107 |
| 9. [Nagrody bossa według sposobu zdobycia](questions/09_rewards_by_way/README.md) | **13** | 27 |
| 10. [Gdzie jeszcze można znaleźć nagrody tego bossa?](questions/10_same_items_elsewhere/README.md) | 54 | **38** |
| 11. [Jaka jest najkrótsza ścieżka między dwoma bossami?](questions/11_shortest_path/README.md) | 94 | **41** |
| 12. [Do jakich miejsc można dojść przez wspólne przedmioty?](questions/12_reachable_places/README.md) | 47 | **26** |

Słowo to nazwa, słowo kluczowe albo wartość. Nie liczą się nawiasy, komentarze i wiersze z parametrami ani widok `links` (44 słowa), którego
MongoDB potrzebuje w pytaniach 11 i 12.

Zapytanie w MongoDB jest krótsze, gdy odpowiedź jest już jednym dokumentem (8, 9), a w Neo4j, gdy odpowiedzią jest ścieżka (10, 11, 12). Pytania 2 i 4
układają ranking miejsc, a Cypher nie ma do tego gotowej funkcji.

Wszystkie warianty sprawdzono w MongoDB 8.3.17 i Neo4j 2026.10.2.

Szybkość zmierzono na losowym grafie o 100 000 węzłów i wyniki dotyczą tylko grafu tej wielkości. Do trzech kroków od początku `$graphLookup` jest
szybszy niż Neo4j, przy czterech czasy są zbliżone, a od pięciu szybsze jest Neo4j. Przy sześciu krokach Neo4j potrzebuje 2,0 ms, MongoDB z jednym
`find` na krok 5,2 ms, a `$graphLookup` 33 ms. Przy 1000 i 10 000 węzłów czasy dla czterech kroków też są zbliżone. Szczegóły są
w [`bench/`](bench/README.md).

## Najdłuższa ścieżka

Krok prowadzi od bossa do jego miejsca albo nagrody, a od przedmiotu do miejsca, w którym można go znaleźć. Połączone są wszystkie 325 par bossów.
Połowę z nich (164) dzielą tylko dwa kroki, bo większość bossów daje ten sam przedmiot, Humanity. Najdalej od siebie są Crossbreed Priscilla i Gwyn:
dzieli ich sześć kroków.

Te ścieżki prowadzą tylko przez nagrody z listy przedmiotów. Pozostałe 43, głównie broń i zbroje, nie skróciłyby żadnej z nich, bo każdą daje
tylko jeden boss. Graf pokazuje 100 ze 137 przedmiotów, a pozostałe 37 nie ma powiązania z żadnym bossem ani miejscem.

<img src="docs/figures/graph.png" alt="Graf bossów, miejsc i przedmiotów. Podświetlone są wszystkie najkrótsze ścieżki od Crossbreed Priscilla do Gwyna" width="100%">

W Cypherze to pytanie jest jednym wzorcem z `ALL SHORTEST`. MongoDB zwraca tylko odległości, dlatego zapytanie szuka z obu końców i zostawia
węzły, w których obie odległości dają w sumie sześć.

## Błędy znalezione przy przepisywaniu

| Błąd | Skutek | Teraz |
|---|---|---|
| teksty 15 przedmiotów przesunięte o jeden wiersz na liście źródłowej | 11 błędnych powiązań przedmiotów z miejscami, 11 brakujących | teksty wróciły na swoje miejsce |
| miejsce wspomniane mimochodem uznane za miejsce przedmiotu | 15 błędnych powiązań | każde powiązanie porównane z tekstem |
| nierozpoznana pisownia, np. „Tomb of Giants” | 1 błędne powiązanie, 10 brakujących | dodane warianty nazw |
| `LIMIT 5` w rankingu z remisem | widać dwa z sześciu miejsc z 60 000 dusz | równe miejsca mają tę samą pozycję |
| obrażenia „Normal” liczone osobno od fizycznych | 55 ataków fizycznych | 60 |

Razem błędnych było 27 ze 190 powiązań przedmiotów z miejscami, a 21 brakowało. Teraz powiązań jest 184.

Przesunięcie widać w jednej z odpowiedzi: Asylum Demon był połączony z Gaping Dragon przez klucz, który daje tylko ten drugi.
Notatnik [`notebooks/tour.ipynb`](notebooks/tour.ipynb) prowadzi od tej odpowiedzi do przyczyny, a wszystkie liczby są
w [`data/README.md`](data/README.md).

## Uruchomienie

Potrzebne są Docker i Python 3.11 lub nowszy.

```bash
git clone https://github.com/kkkaxia/dark-souls-databases.git
cd dark-souls-databases
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
docker compose up -d --wait
python -m soulsdb load
python -m soulsdb compare
python -m soulsdb ask 11 "Pinwheel" "Iron Golem"
```

`load` i `pytest -m databases` usuwają wszystko z bazy Neo4j, z którą się łączą, oraz bazę `soulsdb` w MongoDB. Należy używać kontenerów
z `docker-compose.yml`, a nie bazy z własnymi danymi.

Porty są standardowe. Aby je zmienić, trzeba ustawić `MONGO_PORT`, `NEO4J_HTTP_PORT` i `NEO4J_BOLT_PORT` zarówno dla `docker compose`, jak i dla `python`.
Polecenie `docker compose down -v` usuwa wszystko.

Testy: `pytest` działa bez baz danych, a `pytest -m databases` ładuje obie i porównuje wszystkie odpowiedzi.

## Struktura

```text
data/            fakty w JSON lines, źródła, poprawione powiązania
mongo/, neo4j/   schemat i ładowanie danych
questions/       dwanaście folderów: dwa zapytania, odpowiedź, opis
src/soulsdb/
  build.py, sources.py, links.py   dane z dwóch publicznych plików
  reference.py                     odpowiedzi w zwykłym Pythonie
  databases.py, compare.py         ładowanie, pytania, porównanie
  layout.py, figures.py, page.py   rysunki i strona z grafem
bench/           pomiar na losowym grafie
notebooks/       jedna błędna odpowiedź i jej przyczyna
```

## Ograniczenia

- Powiązania przedmiotów z miejscami pochodzą ze zdań. Zgadzają się ze źródłem, ale źródła nie porównano z grą.
- W danych są tylko 22 miejsca, w których walczy się z bossami. Przedmiot z innego obszaru nie ma tu miejsca.
- Długość w słowach zależy od sposobu zapisania zapytania, więc pokazuje tendencję, a nie dokładną miarę.

## O projekcie

Projekt w parze z przedmiotu Bazy danych dla sztucznej inteligencji na Politechnice Lubelskiej, semestr zimowy 2026/2027. Pierwsza wersja jest
w [historii repozytorium](https://github.com/kkkaxia/dark-souls-databases/commits/main), kod został przepisany w grudniu 2026. Projekt fanowski,
niezwiązany z FromSoftware ani Bandai Namco. Źródła i licencje danych opisuje [`data/README.md`](data/README.md).

Kontakt: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">do góry</a>)</p>
