# Lab 2: cleaning and validation

A schema that describes a correct table, and the damage done by dropping rows that look repeated.

![Planted errors found by the schema, and survival on the Titanic before and after dropping repeated rows](figure.png)

## Does the schema find errors?

The original table passes. Then 20 copies of it get 3 errors of each of 12 kinds, in random rows, so it is known where every error is.

| Planted | Found |
|---|---:|
| 11 kinds that break a rule: a misspelt island, mass in kilograms, a repeated row and others | 660 of 660 |
| mass 500 g too high | 0 of 60 |
| correct rows reported by mistake | 0 |

The last kind of error stays inside the allowed range for a penguin, from 2 to 7 kg. A schema checks whether a value is possible, and
cannot tell whether it is true.

## Rows that only look repeated

The first version cleaned the Titanic table with `drop_duplicates`. The table has no names and no ticket numbers, so two people
with the same values in all eight columns look like one row written twice.

- 111 of 891 passengers disappear, 73 of them with unknown age.
- The share of survivors goes up from 38.4% to 41.3%.
- After missing ages are filled with the median, 5 more rows look like another one. A check for repeated rows would report them as errors.

The last cell of the first version was to add this check, but it called `add_checks`, which `DataFrameSchema` in pandera does not have.
Now a repeated row is recognised by its number, and the check is written in the schema from the start.

## Code

[`validation.py`](../../src/aidb/validation.py) and [`titanic.py`](../../src/aidb/titanic.py), run with `python labs/02_validation/run.py`.
The Titanic table is downloaded once from [seaborn-data](https://github.com/mwaskom/seaborn-data) and its checksum is verified.
