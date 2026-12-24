# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [1.0.0] - 2026-12-24

### Changed

- Notebooks and single query files became one package, `aidb`, with a script, a page and saved numbers for every lab.
- The same twelve questions go to pandas, polars, MongoDB and Neo4j, and the answers are compared with plain Python.
- Both databases start from one `docker-compose.yml`, with a health check and limited memory for Neo4j.
- Lab 2 checks its schema on planted errors instead of a few rows damaged by hand.
- Lab 3 uses photos from scikit-image. The licence of the pictures from the first version is not known.

### Fixed

- Lab 1: the correlation of bill length and depth is counted for each species. For all together it is -0.24, within a species it is from
  +0.39 to +0.65.
- Lab 2: rows that look the same are no longer dropped. On the Titanic table this removed 111 passengers and changed survival from 38.4%
  to 41.3%.
- Lab 2: the check for repeated rows used `add_checks`, which `DataFrameSchema` does not have, and stopped with an error.
- Lab 4: mass is not rounded to 0.01 kg before averaging. For Adelie the mean changes from 3.7009 to 3.7007 kg.
- Labs 4 and 5: a second import no longer adds the same penguins again.

### Added

- A comparison of what the four tools do with missing values.
- Standard errors in lab 4: the changes between 2007 and 2008 are within noise.
- Tests with ten penguins counted by hand, and a test that every saved number can be reproduced.
- Notebook with the main result, README in English and Polish.

## [0.1.0] - 2026-12-04

- Notebooks, queries and configuration of labs 1 to 5 from the course.
