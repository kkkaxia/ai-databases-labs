# All tools together

Twelve questions from the labs in pandas, polars, MongoDB and Neo4j. The reference is a count in plain Python, without any library.

![Four expressions in four tools: counting, sorting, grouping and averaging with missing values](figure.png)

## Twelve questions, 48 equal answers

The questions are listed in [`questions.py`](../src/aidb/questions.py), and all answers are in [`results.json`](results.json). Three of them:

| Question | Answer |
|---|---|
| Mean mass of a species | Gentoo 5.08 kg, Chinstrap 3.73 kg, Adelie 3.70 kg |
| Which species lives where | Gentoo on Biscoe, Chinstrap on Dream, Adelie on all three islands |
| Islands with more than 50 Adelies | Dream 56, Torgersen 52 |

Numbers are compared to nine significant digits, and the order of rows counts only where the question asks for it. The plain Python
version is checked too: the tests contain ten penguins with answers counted by hand.

## What each tool does with a missing value

The table has 11 penguins of unknown sex and 2 that were never measured. The same four expressions, written the first way that comes to mind:

| Expression | pandas | polars | MongoDB | Neo4j |
|---|---|---|---|---|
| sex other than "male" | 176 | 165 | 176 | 165 |
| first row, sorted from the longest bill | 59.6 mm | missing | 59.6 mm | missing |
| groups by sex | 2 | 3 | 3 | 3 |
| mean mass | 4202 g | 4202 g | 4202 g | 4202 g |

The first row holds for pandas with its default types. There the answer depends on how the text column is stored:

| Type of the column `sex` in pandas | sex other than "male" |
|---|---:|
| `str`, `object`, `category` | 176 |
| `string`, also after `read_csv(dtype_backend="numpy_nullable")` | 165 |

There is no simple rule such as "databases do it one way and libraries another". What helps is to write it down: `drop_nulls` or
`IS NOT NULL` when unknown values should be left out, and an explicit condition when they should stay.

## Code

[`missing.py`](../src/aidb/missing.py) and [`plain.py`](../src/aidb/plain.py). Both databases have to run:

```bash
docker compose up -d --wait
python comparison/run.py
```
