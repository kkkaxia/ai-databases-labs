<a id="readme-top"></a>

<p align="right"><a href="README.md">English</a> | <b>Polski</b></p>

<img src="docs/banner.png" alt="Baner z tytułem i grafem, który łączy trzy gatunki pingwinów z trzema wyspami, każda kropka to jeden pingwin" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/ai-databases-labs/ci.yml?style=for-the-badge&label=testy&color=1e2648)](https://github.com/kkkaxia/ai-databases-labs/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-1e2648?style=for-the-badge)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-b5470f?style=for-the-badge)](LICENSE)

# Laboratoria z baz danych dla sztucznej inteligencji

Dwanaście pytań o te same 344 pingwiny, zadanych w pandas, polars, MongoDB i Neo4j. Wszystkie 48 odpowiedzi zgadzają się z obliczeniami
w czystym Pythonie. Narzędzia przestają się zgadzać dopiero wtedy, gdy pytanie nie mówi, co zrobić z brakami danych.

[Laboratoria](#laboratoria) | [Braki danych](#braki-danych-te-same-słowa-dwie-odpowiedzi) | [Znalezione błędy](#błędy-znalezione-przy-przepisywaniu) | [Uruchomienie](#uruchomienie) | [Struktura](#struktura)

## Laboratoria

Opisy laboratoriów są po angielsku.

<table>
<tr>
<td width="50%"><a href="labs/01_tables/README.md"><img src="docs/penguins.gif" alt="Animacja: długość i wysokość dzioba 342 pingwinów. Wspólna linia opada, korelacja wynosi -0,24. Potem punkty dostają kolory gatunków i każda linia rośnie: Adelie +0,39, Chinstrap +0,65, Gentoo +0,64" width="100%"></a><br><b><a href="labs/01_tables/README.md">1. Tabele w pandas i polars</a></b><br>Długość i wysokość dzioba: korelacja -0,24 dla wszystkich pingwinów, a w obrębie gatunku od +0,39 do +0,65.</td>
<td width="50%"><a href="labs/02_validation/README.md"><img src="docs/cards/02_validation.jpg" alt="Dwa słupki: przeżyło 38,4% z 891 osób i 41,3% z 780 osób, które zostały po drop_duplicates" width="100%"></a><br><b><a href="labs/02_validation/README.md">2. Czyszczenie i walidacja</a></b><br>Schemat znajduje 11 z 13 rodzajów błędów niezależnie od wiersza, zamienione cyfry masy w 167 z 301 wierszy, a masy zawyżonej o 500 g nigdy.</td>
</tr>
<tr>
<td><a href="labs/03_images/README.md"><img src="docs/cards/03_images.jpg" alt="Portret astronautki, kot z podobieństwem 0,80 i lustrzane odbicie portretu z podobieństwem 0,70" width="100%"></a><br><b><a href="labs/03_images/README.md">3. Podobieństwo obrazów</a></b><br>Przy porównaniu piksel po pikselu portret jest bliższy zdjęciu kota niż własnemu odbiciu lustrzanemu. Dla 3 z 7 zdjęć bliższe jest jakieś inne zdjęcie.</td>
<td><a href="labs/04_mongodb/README.md"><img src="docs/cards/04_mongodb.jpg" alt="Średnia masa w trzech latach: między 2007 a 2008 rokiem rośnie o 142 g w pomiarach i o 23 g przy tym samym udziale gatunków" width="100%"></a><br><b><a href="labs/04_mongodb/README.md">4. Dokumenty w MongoDB</a></b><br>W 2008 roku średnia masa wzrosła o 142 g, a przy tym samym udziale gatunków o 23 g. Obie zmiany mieszczą się w dwóch błędach standardowych.</td>
</tr>
<tr>
<td><a href="labs/05_neo4j/README.md"><img src="docs/cards/05_neo4j.jpg" alt="Graf pingwinów między trzema gatunkami i trzema wyspami" width="100%"></a><br><b><a href="labs/05_neo4j/README.md">5. Graf w Neo4j</a></b><br>Jeden wzorzec ścieżki pokazuje, kto dzieli wyspę z gatunkiem Gentoo: tylko Adelie, na wyspie Biscoe.</td>
<td><a href="comparison/README.md"><img src="docs/cards/comparison.jpg" alt="Pingwiny o płci innej niż samiec: 176 w pandas z domyślnymi typami i w MongoDB, 165 w polars i Neo4j" width="100%"></a><br><b><a href="comparison/README.md">Wszystkie narzędzia razem</a></b><br>Dwanaście pytań, cztery narzędzia, 48 z 48 odpowiedzi zgodnych.</td>
</tr>
</table>

Notatnik [`notebooks/tour.ipynb`](notebooks/tour.ipynb) pokazuje główny wynik krok po kroku.

## Braki danych: te same słowa, dwie odpowiedzi

Ile pingwinów ma płeć inną niż „male”? W pandas z domyślnymi typami i w MongoDB wychodzi 176, w polars i Neo4j 165. Różnica
to 11 pingwinów, których płci nie zapisano.

<img src="comparison/figure.png" alt="Tabela czterech wyrażeń w czterech narzędziach: liczenie, sortowanie, grupowanie i średnia przy brakach danych" width="100%">

Żadne narzędzie nie ostrzega o różnicy. Dla pandas i MongoDB brak wartości to coś innego niż „male”, a polars i Neo4j uznają wynik takiego
porównania za nieznany i pomijają wiersz. W pandas liczy się nawet typ kolumny: to samo wyrażenie daje 176 dla `str`, `object` i `category`,
a 165 dla typu `string`, który dopuszcza braki i powstaje też po `read_csv(dtype_backend="numpy_nullable")`. Po sortowaniu od najdłuższego
dzioba w polars i Neo4j pierwszy jest pingwin, którego nikt nie zmierzył. Grupowanie według płci daje w pandas dwie grupy, a w pozostałych
narzędziach trzy. We wszystkich czterech zgadza się tylko średnia. Dlatego każde z dwunastu pytań w [`questions.py`](src/aidb/questions.py)
określa, co zrobić z brakami. Szczegóły są w [porównaniu](comparison/README.md).

## Błędy znalezione przy przepisywaniu

| Lab | Błąd | Skutek | Teraz |
|---|---|---|---|
| 1 | jedna korelacja dla wszystkich gatunków | długość i wysokość dzioba wyglądały na ujemnie powiązane | liczona osobno dla gatunków |
| 2 | `drop_duplicates` na tabeli bez nazwisk | na oryginalnej tabeli znika 111 pasażerów, a przeżywalność to 41,3% zamiast 38,4% | skutek jest zmierzony, żaden pasażer nie jest usuwany jako powtórzony |
| 2 | `add_checks`, metoda, której `DataFrameSchema` nie ma | ostatnia komórka kończyła się błędem | schemat pingwinów od razu sprawdza powtórzone numery wierszy |
| 4, 5 | polecenia importu z instrukcji, bez klucza | drugi import podwoiłby dane | kluczem jest numer wiersza, po dwóch importach nadal są 344 pingwiny |

Wnioski z laboratoriów 3, 4 i 5 zostały sprawdzone ponownie i są poprawne.

## Uruchomienie

Potrzebny jest Python 3.11 lub nowszy, a do laboratoriów 4 i 5 oraz porównania także Docker.

```bash
git clone https://github.com/kkkaxia/ai-databases-labs.git
cd ai-databases-labs
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python labs/01_tables/run.py

docker compose up -d --wait
python comparison/run.py
docker compose down -v
```

W każdym folderze jest skrypt `run.py`, który zapisuje obok siebie `figure.png` i `results.json`. Laboratorium 2 raz pobiera tabelę
o Titanicu.

Ładowanie danych zastępuje kolekcję `aidb.penguins` w MongoDB oraz wszystkie węzły `Penguin`, `Species` i `Island` w Neo4j. Jeśli zwykłe
porty są zajęte, można ustawić `MONGODB_PORT`, `NEO4J_HTTP_PORT` i `NEO4J_BOLT_PORT`. Odczytują je i Docker, i skrypty.

Testy: `pytest`. Dziesięć pingwinów z odpowiedziami policzonymi ręcznie przechodzi przez każde narzędzie, a potem wszystkie laboratoria
uruchamiają się od nowa i muszą dać zapisane liczby. Gdy baza nie działa, jej testy są pomijane.

## Struktura

```text
labs/               osobny folder na każde laboratorium: opis, skrypt, rysunek, liczby
comparison/         dwanaście pytań we wszystkich narzędziach
notebooks/          główny wynik krok po kroku
src/aidb/
  penguins.py       czyta plik, te same wiersze dla każdego narzędzia
  questions.py      pytania i porównywanie odpowiedzi
  plain.py          odpowiedzi wzorcowe w czystym Pythonie
  with_pandas.py, with_polars.py, with_mongo.py, with_neo4j.py
  missing.py        cztery wyrażenia na brakach danych
  grouping.py       korelacja, średnie roczne przy tym samym udziale gatunków
  validation.py     schemat i celowo wprowadzone błędy
  titanic.py        pobiera tabelę o Titanicu, usuwa powtórzone wiersze
  images.py         zmiany obrazów i miary podobieństwa
  graph_picture.py  rysuje graf pingwinów
  report.py         zapisuje i czyta results.json
  style.py, fonts/  wygląd wykresów
data/               dane o pingwinach, źródło i licencja
tests/              dziesięć pingwinów ze znanymi odpowiedziami, bazy, zapisane liczby
docker-compose.yml  MongoDB i Neo4j
```

## Ograniczenia

- Tabela ma 344 wiersze. Widać na niej, jak narzędzia rozumieją te same polecenia, ale nic nie wynika z niej o ich szybkości.
- Bazy działają bez haseł i są dostępne tylko z własnego komputera.
- Laboratorium 3 porównuje surowe piksele i kolory na siedmiu zdjęciach. Nie używa wektorów cech z sieci neuronowej.

## O projekcie

Zadania z przedmiotu Bazy danych dla sztucznej inteligencji na Politechnice Lubelskiej, semestr zimowy 2026/2027. Pierwsze wersje są
w [historii repozytorium](https://github.com/kkkaxia/ai-databases-labs/commits/main), kod został przepisany w grudniu 2026. Projekt w parze
z tego samego przedmiotu ma osobne repozytorium: [dark-souls-databases](https://github.com/kkkaxia/dark-souls-databases). Źródła danych opisuje
[`data/README.md`](data/README.md).

Kontakt: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">do góry</a>)</p>
