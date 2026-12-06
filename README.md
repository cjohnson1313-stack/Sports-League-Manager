# Sports League Manager (Soccer)

A command-line program for running a soccer league. You record match results, and the program keeps the standings, player goal counts, player ratings and team form up to date automatically. The season's goal log is cleaned with Pandas, and a Pandas season report and matplotlib charts show top scorers, home advantage, when goals are scored and more.

**Team:** Raina Ghosh & Cora Johnson
**Course:** BTE 320, 2026

## Features

- **Teams and players:** add teams, and players in four positions (Forward, Midfielder, Defender, Goalkeeper)
- **Record results:** enter a score and, for each goal, the scorer, the minute and the type (open play, penalty, header, free kick); both teams' records update automatically
- **Live standings:** 3 points for a win, 1 for a draw. Teams level on points are separated by their results against each other (head-to-head), then by goal difference, then by goals scored. Includes each team's form over the last 5 games (oldest to newest)
- **Player ratings:** each position has its own formula (forwards for goals; defenders and goalkeepers also for clean sheets)
- **League rules enforced:** a team can't play itself, each team hosts each opponent only once, every goal needs a scorer from the right team, and positions must be valid
- **Error handling:** bad input (letters instead of numbers, unknown team codes, wrong player IDs, impossible minutes) shows a clear message without crashing
- **Data cleaning:** `goal_log.csv` has the kind of mistakes a real scorer's sheet has (messy column names, untidy IDs, a goal entered twice, missing minutes and goal types), and menu option 7 shows each cleaning step
- **Pandas season report:** match statistics, home vs away results, types of result, goals home vs away per team, biggest wins, top scorers, goals by position and type, when goals are scored, correlation between goals and points, top player ratings
- **Charts:** goals scored vs points (scatter), minute of each goal (histogram), goals per match (box plot), goals by position (box plot by position)
- **CSV export:** saves `standings.csv`, `match_results.csv` and `goals_clean.csv`

## Concepts used (and the lecture they come from)

| Concept | Where it appears |
|---|---|
| Strings (Lecture 3) | `clean_code()` uses `strip()` and `upper()`; f-strings for all output |
| Lists, tuples, dictionaries, sets (Lecture 4) | `League.matches` (list), each goal is a `(match, team, player, minute, type)` tuple, `League.teams` / `League.players` / `POSITION_CLASSES` (dictionaries), `League.fixtures_played` (set of `(home, away)` tuples) |
| Functions (Lecture 5) | input helpers, functions passed to `sorted(key=...)` and `apply()` |
| Recursion (Lecture 6) | `League.break_tie()`: the head-to-head tiebreaker calls itself on each group that is still tied |
| Sorting (Lecture 7) | `sorted()` with a `key` function for the tiebreaker and player ratings |
| Exceptions and assert (Lecture 8) | `LeagueError`, `try` / `except` / `else` in the input helpers and menu, `FileNotFoundError` when reading the CSV, `assert` in the cleaning step |
| Classes, encapsulation, magic methods (Lecture 9) | `Team`, `Match`, `League`; private attributes (`self.__wins`) with getter methods; `__str__` |
| Inheritance, abstract classes, polymorphism (Lecture 10) | `Player(ABC)` with abstract `rating()`; `Forward`, `Midfielder`, `Defender`, `Goalkeeper` each override it; `POSITION` class attribute; `LeagueError(Exception)` |
| Pandas (Intro to Pandas) | DataFrames built from dictionaries, `read_csv`, `to_csv`, `head`, `info`, `shape`, `rename`, `drop_duplicates`, `isnull().sum()`, `fillna`, `dropna`, `describe`, `value_counts`, `corr`, `loc`, `iloc`, filtering with `&`, `\|` and `isin`, `apply` with our own functions |
| matplotlib (Intro to Pandas) | `plot(kind="scatter")`, `plot(kind="hist")`, `plot(kind="box")`, `boxplot(by="position")` |

## How to run

**In Google Colab:** copy everything in `league_manager.py` into a single code cell and run it. If `goal_log.csv` isn't uploaded to Colab, the program reads it straight from this repository.

**On your own computer** (keep `goal_log.csv` in the same folder):

```
pip install -r requirements.txt
python league_manager.py
```

The program starts with a sample season already played (6 teams, 30 players, 15 matches, 41 goals), so the standings and report have data right away. Each team still has 5 "return" matches left to enter with menu option 4.

## Example output

```
                 Team  P  W  D  L  GF  GA  GD  Pts       Form
1        Riverside FC  5  4  1  0  11   3   8   13  W W D W W
2  Westbrook Athletic  5  3  0  2   9   8   1    9  W W L L W
3    Northgate United  5  2  2  1   8   5   3    8  L D W W D
```
