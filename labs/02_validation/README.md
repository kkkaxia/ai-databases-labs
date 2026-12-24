# Lab 2: cleaning and validation

A schema that describes a correct table, and the damage done by dropping rows that look repeated.

![Kinds of errors found by the schema, and survival on the Titanic before and after dropping repeated rows](figure.png)

## Does the schema find errors?

The original table passes. Then each of 13 kinds of errors is made in every one of the 342 measured rows, half of the rows at a time, so it
is known where every error is and which rows are still correct.

| Error | Found |
|---|---|
| 11 kinds, among them a misspelt island, mass in kilograms and a repeated row | in every row |
| first two digits of the mass swapped | in 167 of 301 rows |
| mass 500 g too high | in no row |

- No correct row is reported.
- For the first 11 kinds the row does not matter: the rule is broken every time.
- Swapped digits are found when the result is outside the allowed range, from 2 to 7 kg. 3750 g becomes 7350 g and is reported, 3650 g
  becomes 6350 g and passes. In 41 rows both digits are the same, so nothing changes and they are not counted.
- A mass 500 g too high stays in the range for every penguin in the table. A schema checks whether a value is possible, and cannot tell
  whether it is true.

## Rows that only look repeated

The first version cleaned the Titanic table with `drop_duplicates`. The table has no names and no ticket numbers, so two people
with the same values in all eight columns look like one row written twice.

| Table | Rows before | Rows after | Survived before | Survived after |
|---|---:|---:|---:|---:|
| original | 891 | 780 | 38.4% | 41.3% |
| copy damaged on purpose, as in the first version | 892 | 779 | 38.5% | 41.2% |

- In the original table 111 passengers disappear, 73 of them with unknown age.
- The first version worked on the damaged copy: four wrong values and one row repeated on purpose. It also dropped the one passenger whose
  sex had been overwritten.
- After missing ages are filled with the median, 5 more rows look like another one. A check for repeated rows would report them as errors.

The last cell of the first version was to add this check, but it called `add_checks`, which `DataFrameSchema` in pandera does not have.
The new schema describes the penguins and recognises a repeated row by its number. The Titanic table is used only to measure what
`drop_duplicates` does, and no schema checks it.

## Code

[`validation.py`](../../src/aidb/validation.py) and [`titanic.py`](../../src/aidb/titanic.py), run with `python labs/02_validation/run.py`.
The Titanic table is downloaded once from [seaborn-data](https://github.com/mwaskom/seaborn-data) and its checksum is verified.
