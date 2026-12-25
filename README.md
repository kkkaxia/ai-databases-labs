<a id="readme-top"></a>

<p align="right"><b>English</b> | <a href="README.pl.md">Polski</a></p>

<img src="docs/banner.png" alt="Banner with the title and a graph that joins three penguin species with three islands, one dot for every penguin" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/ai-databases-labs/ci.yml?style=for-the-badge&label=tests&color=1e2648)](https://github.com/kkkaxia/ai-databases-labs/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-1e2648?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/license-MIT-b5470f?style=for-the-badge)](LICENSE)

# Databases for AI labs

Twelve questions about the same 344 penguins, asked in pandas, polars, MongoDB and Neo4j. All 48 answers agree with a count in plain
Python. The tools stop agreeing when a question does not say what to do with missing values.

[Labs](#labs) | [Missing values](#missing-values-the-same-words-two-answers) | [Mistakes found](#mistakes-found-while-rewriting) | [Run it](#run-it) | [Structure](#structure)

## Labs

<table>
<tr>
<td width="50%"><a href="labs/01_tables/README.md"><img src="docs/penguins.gif" alt="Animation of bill length and depth of 342 penguins. One line for all of them falls, correlation -0.24. Then the points get the colours of the species and every line rises: Adelie +0.39, Chinstrap +0.65, Gentoo +0.64" width="100%"></a><br><b><a href="labs/01_tables/README.md">1. Tables in pandas and polars</a></b><br>Bill length and depth: correlation -0.24 for all penguins, from +0.39 to +0.65 within a species.</td>
<td width="50%"><a href="labs/02_validation/README.md"><img src="docs/cards/02_validation.jpg" alt="Two bars: 38.4% of 891 people survived, 41.3% of the 780 left after drop_duplicates" width="100%"></a><br><b><a href="labs/02_validation/README.md">2. Cleaning and validation</a></b><br>A schema finds 11 of 13 kinds of errors in whichever row they are, swapped digits of the mass in 167 of 301 rows, and 500 g too much never.</td>
</tr>
<tr>
<td><a href="labs/03_images/README.md"><img src="docs/cards/03_images.jpg" alt="Portrait of an astronaut, a cat with similarity 0.80 and the mirrored portrait with 0.70" width="100%"></a><br><b><a href="labs/03_images/README.md">3. Picture similarity</a></b><br>Compared pixel by pixel, a portrait is closer to a cat than to its own mirror image. For 3 of 7 photos some other photo is closer.</td>
<td><a href="labs/04_mongodb/README.md"><img src="docs/cards/04_mongodb.jpg" alt="Mean mass in three years: from 2007 to 2008 it grows by 142 g as measured and by 23 g with the same mix of species" width="100%"></a><br><b><a href="labs/04_mongodb/README.md">4. Documents in MongoDB</a></b><br>In 2008 the mean mass grew by 142 g, and with the same mix of species by 23 g. Both changes are within two standard errors.</td>
</tr>
<tr>
<td><a href="labs/05_neo4j/README.md"><img src="docs/cards/05_neo4j.jpg" alt="Graph of penguins between three species and three islands" width="100%"></a><br><b><a href="labs/05_neo4j/README.md">5. A graph in Neo4j</a></b><br>One path pattern answers which species share an island with Gentoo: only Adelie, on Biscoe.</td>
<td><a href="comparison/README.md"><img src="docs/cards/comparison.jpg" alt="Penguins with sex other than male: 176 in pandas with default types and in MongoDB, 165 in polars and Neo4j" width="100%"></a><br><b><a href="comparison/README.md">All tools together</a></b><br>Twelve questions, four tools, 48 of 48 answers equal.</td>
</tr>
</table>

The notebook [`notebooks/tour.ipynb`](notebooks/tour.ipynb) goes through the main result step by step.

## Missing values: the same words, two answers

"How many penguins have a sex other than male?" In pandas with its default types and in MongoDB the answer is 176, in polars and Neo4j it
is 165. The difference is 11 penguins whose sex was not recorded.

<img src="comparison/figure.png" alt="Table of four expressions in four tools: counting, sorting, grouping and averaging with missing values" width="100%">

No tool gives a warning. pandas and MongoDB treat a missing value as different from "male". polars and Neo4j treat the comparison as
unknown and drop the row. In pandas even the column type matters: the same expression gives 176 for `str`, `object` and `category`, and 165
for the nullable `string`, which is also what `read_csv(dtype_backend="numpy_nullable")` produces. Sorting from the longest bill puts a penguin that was never measured first in polars and Neo4j. Grouping by sex
gives two groups in pandas and three elsewhere. Only the mean is the same in all four. The twelve questions in
[`questions.py`](src/aidb/questions.py) therefore say what to do with missing values. Details: [comparison](comparison/README.md).

## Mistakes found while rewriting

| Lab | Mistake | Effect | Now |
|---|---|---|---|
| 1 | one correlation for all species | bill length and depth looked negatively related | counted for each species |
| 2 | `drop_duplicates` on a table without names | on the original table 111 passengers disappear and survival is 41.3% instead of 38.4% | the effect is measured, no passenger is removed as repeated |
| 2 | `add_checks`, a method that `DataFrameSchema` does not have | the last cell stopped with an error | the penguin schema checks repeated row numbers from the start |
| 4, 5 | import commands from the assignment, without a key | a second import would double the data | row number as the key, still 344 penguins after two imports |

The conclusions of labs 3, 4 and 5 were checked again and hold.

## Run it

Python 3.11 or newer, and Docker for labs 4, 5 and the comparison.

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

Every folder has its own `run.py`, which writes `figure.png` and `results.json` next to itself. Lab 2 downloads the Titanic table once.

Loading replaces the collection `aidb.penguins` in MongoDB and all nodes `Penguin`, `Species` and `Island` in Neo4j. If the usual ports are
taken, set `MONGODB_PORT`, `NEO4J_HTTP_PORT` and `NEO4J_BOLT_PORT`. Both Docker and the scripts read them.

Tests: `pytest`. Ten penguins with answers counted by hand go through every tool, then all labs run again and must give the saved numbers.
Tests of a database that is not running are skipped.

## Structure

```text
labs/               one folder per lab: page, script, figure, numbers
comparison/         the twelve questions in all tools
notebooks/          the main result step by step
src/aidb/
  penguins.py       reads the file, the same rows for every tool
  questions.py      the questions and the comparison of answers
  plain.py          reference answers in plain Python
  with_pandas.py, with_polars.py, with_mongo.py, with_neo4j.py
  missing.py        four expressions on missing values
  grouping.py       correlation, yearly means with the same mix of species
  validation.py     schema and errors made on purpose
  titanic.py        downloads the Titanic table, drops repeated rows
  images.py         picture changes and similarity measures
  graph_picture.py  draws the penguin graph
  report.py         saves and reads results.json
  style.py, fonts/  look of the charts
data/               the penguins, source and licence
tests/              ten penguins with known answers, databases, saved numbers
docker-compose.yml  MongoDB and Neo4j
```

## Limitations

- The table has 344 rows. It shows how the tools differ in meaning, and says nothing about their speed.
- The databases run without passwords and are open only to the local computer.
- Lab 3 compares raw pixels and colours on seven photos. Embeddings from a neural network are not used.

## About

Coursework from Databases for Artificial Intelligence at Lublin University of Technology, autumn 2026. The first versions are in the
[history](https://github.com/kkkaxia/ai-databases-labs/commits/main), the code was rewritten in December 2026. The pair project from the same
course is a separate repository: [dark-souls-databases](https://github.com/kkkaxia/dark-souls-databases). Sources of the data:
[`data/README.md`](data/README.md).

Contact: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
