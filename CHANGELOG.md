# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [1.0.1] - 2026-12-25

### Added

- `docs/penguins.gif`: bill length and depth of 342 penguins, first with one falling line, then with a rising line for each species. It takes
  the place of the card of lab 1 in both READMEs and is also on the page of the lab. `python labs/01_tables/animate.py` draws it without a
  database.
- Tests that compare the animation and its descriptions with `results.json` and check that no label covers a point.

### Fixed

- README: `python3 -m venv .venv` instead of `python -m venv .venv`. A clean macOS has no `python` command until the environment is active.

## [1.0.0] - 2026-12-24

### Changed

- Notebooks and single query files became one package, `aidb`, with a script, a page and saved numbers for every lab.
- The same twelve questions go to pandas, polars, MongoDB and Neo4j, and the answers are compared with plain Python.
- Both databases start from one `docker-compose.yml`, with a health check and limited memory for Neo4j.
- Lab 2 has a schema for the penguins, checked with 13 kinds of errors in every measured row instead of a few rows damaged by hand.
- Lab 3 uses photos from scikit-image. The licence of the pictures from the first version is not known.

### Fixed

- Lab 1: the correlation of bill length and depth is counted for each species. For all together it is -0.24, within a species it is from
  +0.39 to +0.65.
- Lab 2: passengers who look the same are no longer treated as repeated rows. On the original Titanic table `drop_duplicates` removes 111 of
  them and changes survival from 38.4% to 41.3%. The first version used a copy damaged on purpose, 892 rows before and 779 after, where it
  changed from 38.5% to 41.2%.
- Lab 2: the check for repeated rows used `add_checks`, which `DataFrameSchema` does not have, and stopped with an error. The penguin schema
  checks repeated row numbers from the start. The Titanic table has no schema now.
- Lab 4: mass is not rounded to 0.01 kg before averaging. For Adelie the mean changes from 3.7009 to 3.7007 kg.
- Labs 4 and 5: a second import no longer adds the same penguins again. The import commands from the assignment did.

### Added

- A comparison of what the four tools do with missing values, and of text types in pandas.
- Standard errors in lab 4: all changes between years are within noise.
- Tests with ten penguins counted by hand, and a test that every saved number can be reproduced.
- Notebook with the main result, README in English and Polish.

## [0.1.0] - 2026-12-04

- Notebooks, queries and configuration of labs 1 to 5 from the course.
