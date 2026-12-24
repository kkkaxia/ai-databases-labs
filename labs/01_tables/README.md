# Lab 1: tables in pandas and polars

Loading a table, filtering, grouping and correlation. The first version used the penguins from the seaborn collection.

![Bill length and depth of 342 penguins with a line for each species and one for all together](figure.png)

## What came out

| Penguins | Correlation of bill length and depth |
|---|---:|
| all 342 measured | -0.24 |
| Adelie | +0.39 |
| Chinstrap | +0.65 |
| Gentoo | +0.64 |

- The heat map in the first version had one number for all species, -0.24. It suggests that longer bills are shallower. Within every
  species it is the other way round, and only the long, shallow bills of Gentoos turn the total negative.
- pandas and polars answer all [twelve questions](../../src/aidb/questions.py) the same as plain Python.
- Without a word about missing values they differ: 176 penguins are "not male" in pandas and 165 in polars. This holds for
  the pandas types `str`, `object` and `category`. With the nullable `string` type pandas also gives 165. More on this in the
  [comparison](../../comparison/README.md).

## Code

[`with_pandas.py`](../../src/aidb/with_pandas.py), [`with_polars.py`](../../src/aidb/with_polars.py) and
[`grouping.py`](../../src/aidb/grouping.py), run with `python labs/01_tables/run.py`.
