# Lab 4: documents in MongoDB

A penguin is one document, and every answer is one aggregation pipeline.

![Mean mass in 2007, 2008 and 2009 as measured and with the same mix of species, next to the share of Gentoos](figure.png)

## Why the mean mass changed

The mean of all weighed penguins grew by 142 g from 2007 to 2008. Gentoos are the heaviest species, and their share grew from 31% to 40%
in that time. The second line gives every species the same share in each year.

| Change, in grams | As measured | Standard error | Same mix of species | Standard error |
|---|---:|---:|---:|---:|
| 2007 to 2008 | +142 | 106 | +23 | 66 |
| 2008 to 2009 | -56 | 106 | -5 | 61 |
| 2007 to 2009 | +86 | 107 | +17 | 62 |

The first report already explained the changes by the share of Gentoos, and this is confirmed. The standard errors are new. All six changes
are smaller than two standard errors, so they are within noise: the table does not show that the penguins of one year were heavier than
those of another.

## Things to watch

- "Lighter than 3000 g" finds 9 penguins as a filter and 11 as an expression in `$expr`. In an expression null is less than any number,
  so the two penguins that were never weighed are counted as light.
- The import command `mongoimport` came from the assignment, so it is not in the history of this repository. It gives every document a new
  key, and running it again would double the collection. Now the row number is the key, and after
  two imports there are still 344 documents.

All twelve answers agree with plain Python.

## Code

[`with_mongo.py`](../../src/aidb/with_mongo.py) and [`grouping.py`](../../src/aidb/grouping.py). Start the database and run the lab:

```bash
docker compose up -d --wait
python labs/04_mongodb/run.py
```
