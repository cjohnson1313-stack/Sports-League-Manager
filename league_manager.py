"""
Sports League Manager (Soccer)
BTE 320 pair-programming capstone - Raina Ghosh & Cora Johnson

Uses only what we covered in class: basic Python, lists, tuples,
dictionaries, sets, functions, recursion, exceptions, OOP (classes,
encapsulation, inheritance, abstract classes, polymorphism), Pandas
and matplotlib plots.

How it works:
  - A League holds Teams, and each Team has Players.
  - Player is an abstract class: every position (Forward, Midfielder,
    Defender, Goalkeeper) is a subclass with its own rating formula.
  - The sample season's goals are read from goal_log.csv, which has a few
    mistakes in it, so it is cleaned with Pandas before it is used.
  - Recording a match updates both teams' records and the scorers' goals.
  - The standings are ordered with a recursive head-to-head tiebreaker.
  - The season report and the charts are made with Pandas.

Scoring rules: a win = 3 points, a draw = 1 point, a loss = 0 points.
Teams level on points are separated by their results against each other,
then by goal difference, then by goals scored.
"""

from abc import ABC, abstractmethod
import pandas as pd
import matplotlib.pyplot as plt

POINTS_FOR_WIN = 3
POINTS_FOR_DRAW = 1
GOAL_LOG_FILE = "goal_log.csv"
# used in Colab when goal_log.csv has not been uploaded
GOAL_LOG_URL = ("https://raw.githubusercontent.com/cjohnson1313-stack/"
                "Sports-League-Manager/main/goal_log.csv")


class LeagueError(Exception):
    """Our own error type, raised whenever something breaks a league rule.
    It inherits from Python's built-in Exception class. (Lectures 8 and 10)"""
    pass


# ---------------------------------------------------------------------
# Players: an abstract class with one subclass per position (Lecture 10)
# ---------------------------------------------------------------------
class Player(ABC):
    """One player on one team. You can't make a plain Player, only one of
    the subclasses below, because rating() is an abstract method."""

    POSITION = "Player"      # class attribute, each subclass replaces it

    def __init__(self, player_id, name, team_code):
        self.player_id = player_id
        self.name = name
        self.team_code = team_code
        self.__goals = 0     # private attribute (Lecture 9: encapsulation)

    # getter: other code can read the goal count but not change it directly
    def get_goals(self):
        return self.__goals

    def score_goal(self):
        self.__goals += 1

    @abstractmethod
    def rating(self, team):
        """Season rating. Each position works it out differently."""
        pass

    def __str__(self):
        return f"  [{self.player_id}] {self.name} ({self.POSITION}) - {self.get_goals()} goal(s)"


# Polymorphism: the same method name, rating(), does something different
# in each subclass. Subclasses use get_goals() because self.__goals is private.
class Forward(Player):
    POSITION = "Forward"

    def rating(self, team):
        return self.get_goals() * 3


class Midfielder(Player):
    POSITION = "Midfielder"

    def rating(self, team):
        return self.get_goals() * 4 + team.get_wins()


class Defender(Player):
    POSITION = "Defender"

    def rating(self, team):
        return self.get_goals() * 5 + team.get_clean_sheets() * 2


class Goalkeeper(Player):
    POSITION = "Goalkeeper"

    def rating(self, team):
        return self.get_goals() * 6 + team.get_clean_sheets() * 4


# dictionary: position name -> the class to create (Lecture 4)
POSITION_CLASSES = {
    "Forward": Forward,
    "Midfielder": Midfielder,
    "Defender": Defender,
    "Goalkeeper": Goalkeeper,
}


# ---------------------------------------------------------------------
# Teams and matches
# ---------------------------------------------------------------------
class Team:
    """A team, its players, and its record for the season.
    The record is kept in private attributes and read with getters, so it
    can only change through update_record(). (Lecture 9)"""

    def __init__(self, code, name):
        self.code = code            # short ID, e.g. "RIV"
        self.name = name
        self.players = []           # list of Player objects
        self.__wins = 0
        self.__draws = 0
        self.__losses = 0
        self.__goals_for = 0
        self.__goals_against = 0
        self.__clean_sheets = 0     # games where the team conceded 0

    def add_player(self, player):
        self.players.append(player)

    def has_player(self, player_id):
        for player in self.players:
            if player.player_id == player_id:
                return True
        return False

    def update_record(self, scored, conceded):
        """Called after every match this team plays."""
        self.__goals_for += scored
        self.__goals_against += conceded
        if conceded == 0:
            self.__clean_sheets += 1
        if scored > conceded:
            self.__wins += 1
        elif scored == conceded:
            self.__draws += 1
        else:
            self.__losses += 1

    # ----- getters -----
    def get_wins(self):
        return self.__wins

    def get_draws(self):
        return self.__draws

    def get_losses(self):
        return self.__losses

    def get_goals_for(self):
        return self.__goals_for

    def get_goals_against(self):
        return self.__goals_against

    def get_clean_sheets(self):
        return self.__clean_sheets

    def get_played(self):
        return self.__wins + self.__draws + self.__losses

    def get_points(self):
        return self.__wins * POINTS_FOR_WIN + self.__draws * POINTS_FOR_DRAW

    def get_goal_difference(self):
        return self.__goals_for - self.__goals_against

    def __str__(self):
        return (f"[{self.code}] {self.name} - {self.get_points()} pts "
                f"({self.__wins}W {self.__draws}D {self.__losses}L)")


class Match:
    """One finished game between a home team and an away team."""

    def __init__(self, number, round_number, home, away, home_goals, away_goals):
        self.number = number            # 1, 2, 3 ... in the order played
        self.round_number = round_number
        self.home = home                # Team object
        self.away = away                # Team object
        self.home_goals = home_goals
        self.away_goals = away_goals

    def result(self):
        """'H' = home win, 'A' = away win, 'D' = draw."""
        if self.home_goals > self.away_goals:
            return "H"
        elif self.home_goals < self.away_goals:
            return "A"
        return "D"

    def involves(self, team):
        return team is self.home or team is self.away

    def goals_for(self, team):
        if team is self.home:
            return self.home_goals
        return self.away_goals

    def goals_against(self, team):
        if team is self.home:
            return self.away_goals
        return self.home_goals

    def result_for(self, team):
        """'W', 'D' or 'L' from one team's point of view."""
        scored = self.goals_for(team)
        conceded = self.goals_against(team)
        if scored > conceded:
            return "W"
        elif scored == conceded:
            return "D"
        return "L"

    def __str__(self):
        return (f"Round {self.round_number}  {self.home.name} {self.home_goals} - "
                f"{self.away_goals} {self.away.name}")


# ---------------------------------------------------------------------
# The league
# ---------------------------------------------------------------------
class League:
    """Holds all the teams, players, matches and goals, and runs the rules."""

    def __init__(self, name):
        self.name = name
        self.teams = {}               # dictionary: team code -> Team
        self.players = {}             # dictionary: player_id -> Player
        self.matches = []             # list of every Match played
        self.goals = []               # list of tuples, one per goal:
                                      # (match number, team code, player_id, minute, type)
        self.fixtures_played = set()  # set of (home code, away code) tuples

    # ----- adding things -----
    def add_team(self, code, name):
        if code == "" or name == "":
            raise LeagueError("The team code and name can't be empty.")
        if code in self.teams:
            raise LeagueError(f"A team with code {code} already exists.")
        self.teams[code] = Team(code, name)

    def add_player(self, player_id, name, position, team_code):
        if player_id in self.players:
            raise LeagueError(f"A player with ID {player_id} already exists.")
        if position not in POSITION_CLASSES:
            raise LeagueError(f"{position} is not a position. Choose from: "
                              + ", ".join(POSITION_CLASSES))
        team = self.find_team(team_code)
        player_class = POSITION_CLASSES[position]
        player = player_class(player_id, name, team_code)
        team.add_player(player)
        self.players[player_id] = player

    # ----- looking things up -----
    def find_team(self, code):
        if code not in self.teams:
            raise LeagueError(f"There is no team with code {code}.")
        return self.teams[code]

    def find_player(self, player_id):
        if player_id not in self.players:
            raise LeagueError(f"There is no player with ID {player_id}.")
        return self.players[player_id]

    def player_rating(self, player):
        team = self.teams[player.team_code]
        return player.rating(team)    # polymorphism: Python picks the right formula

    # ----- recording a match -----
    def check_fixture(self, home_code, away_code):
        """Makes sure these two teams are allowed to play this match."""
        home = self.find_team(home_code)
        away = self.find_team(away_code)
        if home is away:
            raise LeagueError("A team can't play against itself.")
        if (home_code, away_code) in self.fixtures_played:
            raise LeagueError(f"{home.name} has already hosted {away.name} this season.")
        return home, away

    def current_round(self):
        """Every round, each team plays once, so a round has teams // 2 games."""
        games_per_round = max(1, len(self.teams) // 2)
        return len(self.matches) // games_per_round + 1

    def record_match(self, home_code, away_code, home_goals, away_goals,
                     home_scorers, away_scorers):
        """home_scorers and away_scorers are lists of (player_id, minute, type)
        tuples, one tuple per goal. minute can be None if it wasn't written down."""

        # check every rule BEFORE changing anything
        home, away = self.check_fixture(home_code, away_code)
        if home_goals < 0 or away_goals < 0:
            raise LeagueError("Goals can't be negative.")
        if len(home_scorers) != home_goals or len(away_scorers) != away_goals:
            raise LeagueError("There must be exactly one scorer for each goal.")
        for player_id, minute, goal_type in home_scorers:
            if not home.has_player(player_id):
                raise LeagueError(f"{player_id} does not play for {home.name}.")
        for player_id, minute, goal_type in away_scorers:
            if not away.has_player(player_id):
                raise LeagueError(f"{player_id} does not play for {away.name}.")

        # all good: update the match list, teams, players and goal list
        match = Match(len(self.matches) + 1, self.current_round(),
                      home, away, home_goals, away_goals)
        self.matches.append(match)
        self.fixtures_played.add((home_code, away_code))
        home.update_record(home_goals, away_goals)
        away.update_record(away_goals, home_goals)

        for team_code, scorers in ((home_code, home_scorers), (away_code, away_scorers)):
            for player_id, minute, goal_type in scorers:
                self.players[player_id].score_goal()
                self.goals.append((match.number, team_code, player_id, minute, goal_type))
        return match

    def recent_form(self, team, how_many=5):
        """Returns a string like 'W W D L W' for the team's last few matches,
        oldest first."""
        results = []
        for match in self.matches:
            if match.involves(team):
                results.append(match.result_for(team))
        return " ".join(results[-how_many:])

    # ----- standings order, with a recursive tiebreaker (Lecture 6) -----
    def split_by_score(self, teams, scores):
        """Groups teams that have the same score.
        scores is a dictionary: team code -> number.
        Returns a list of groups (lists), highest score first."""
        groups = {}
        for team in teams:
            score = scores[team.code]
            if score not in groups:
                groups[score] = []
            groups[score].append(team)
        ordered = []
        for score in sorted(groups, reverse=True):
            ordered.append(groups[score])
        return ordered

    def head_to_head_points(self, teams):
        """Points each team earned only in the games between these teams."""
        points = {}
        for team in teams:
            points[team.code] = 0
        for match in self.matches:
            if match.home in teams and match.away in teams:
                for team in (match.home, match.away):
                    result = match.result_for(team)
                    if result == "W":
                        points[team.code] += POINTS_FOR_WIN
                    elif result == "D":
                        points[team.code] += POINTS_FOR_DRAW
        return points

    def break_tie(self, tied_teams):
        """RECURSIVE. Puts teams that are level on points in order.

        1. Make a mini-table of only the games between the tied teams.
        2. If that splits them into smaller groups, call break_tie() again on
           each group that is still tied (the mini-table can change once
           some teams are removed, so it has to be worked out again).
        3. Base cases: only one team left, or head-to-head can't separate
           them, so we fall back to goal difference, then goals scored.
        """
        if len(tied_teams) <= 1:                      # base case 1
            return tied_teams

        h2h = self.head_to_head_points(tied_teams)
        groups = self.split_by_score(tied_teams, h2h)

        if len(groups) == 1:                          # base case 2
            return sorted(tied_teams, key=overall_tiebreak, reverse=True)

        ordered = []
        for group in groups:
            ordered = ordered + self.break_tie(group)  # recursive call, smaller group
        return ordered

    def standings_order(self):
        """Every team, top of the table first."""
        points = {}
        for team in self.teams.values():
            points[team.code] = team.get_points()
        ordered = []
        for group in self.split_by_score(list(self.teams.values()), points):
            ordered = ordered + self.break_tie(group)
        return ordered

    # ----- Pandas tables, each built from a dictionary of lists -----
    def standings_dataframe(self):
        data = {"Team": [], "P": [], "W": [], "D": [], "L": [], "GF": [],
                "GA": [], "GD": [], "Pts": [], "Form": []}
        for team in self.standings_order():
            data["Team"].append(team.name)
            data["P"].append(team.get_played())
            data["W"].append(team.get_wins())
            data["D"].append(team.get_draws())
            data["L"].append(team.get_losses())
            data["GF"].append(team.get_goals_for())
            data["GA"].append(team.get_goals_against())
            data["GD"].append(team.get_goal_difference())
            data["Pts"].append(team.get_points())
            data["Form"].append(self.recent_form(team))
        positions = list(range(1, len(self.teams) + 1))
        return pd.DataFrame(data, index=positions)    # index = league position

    def players_dataframe(self):
        data = {"player": [], "team": [], "position": [], "goals": [], "rating": []}
        for player in self.players.values():
            data["player"].append(player.name)
            data["team"].append(self.teams[player.team_code].name)
            data["position"].append(player.POSITION)
            data["goals"].append(player.get_goals())
            data["rating"].append(self.player_rating(player))
        return pd.DataFrame(data)

    def matches_dataframe(self):
        data = {"match": [], "round": [], "home_team": [], "away_team": [],
                "home_goals": [], "away_goals": [], "result": [],
                "total_goals": [], "margin": []}
        for match in self.matches:
            data["match"].append(match.number)
            data["round"].append(match.round_number)
            data["home_team"].append(match.home.name)
            data["away_team"].append(match.away.name)
            data["home_goals"].append(match.home_goals)
            data["away_goals"].append(match.away_goals)
            data["result"].append(match.result())
            data["total_goals"].append(match.home_goals + match.away_goals)
            data["margin"].append(abs(match.home_goals - match.away_goals))
        return pd.DataFrame(data)

    def goals_dataframe(self):
        data = {"match": [], "team": [], "scorer_id": [], "minute": [], "type": []}
        for match_number, team_code, player_id, minute, goal_type in self.goals:
            data["match"].append(match_number)
            data["team"].append(team_code)
            data["scorer_id"].append(player_id)
            data["minute"].append(minute)
            data["type"].append(goal_type)
        goals = pd.DataFrame(data)
        # apply() with our own functions to add readable columns
        goals["scorer"] = goals["scorer_id"].apply(self.player_name)
        goals["position"] = goals["scorer_id"].apply(self.player_position)
        return goals

    def player_name(self, player_id):
        return self.players[player_id].name

    def player_position(self, player_id):
        return self.players[player_id].POSITION

    # ----- printing -----
    def print_standings(self):
        print(f"\n========== {self.name} Standings ==========")
        print(self.standings_dataframe())

    def print_report(self):
        matches = self.matches_dataframe()
        if len(self.matches) == 0:
            print("No matches played yet, so there is nothing to report.")
            return
        standings = self.standings_dataframe()
        goals = self.goals_dataframe()

        print(f"\n========== {self.name} - Season Report ==========")

        # 1. Overview
        print("\n--- Overview ---")
        print(f"Teams: {len(self.teams)}   Players: {len(self.players)}   "
              f"Matches played: {matches.shape[0]}")
        print(f"Total goals: {matches['total_goals'].sum()}   "
              f"Average goals per match: {matches['total_goals'].mean():.2f}")
        print("\nSummary statistics per match:")
        print(matches[["total_goals", "margin"]].describe())

        # 2. Leader and bottom: loc finds by label (position 1),
        #    iloc finds by row number (-1 = last row)
        leader = standings.loc[1]
        bottom = standings.iloc[-1]
        print(f"\nTop of the table: {leader['Team']} with {leader['Pts']} points")
        print(f"Bottom of the table: {bottom['Team']} with {bottom['Pts']} points")

        # 3. Home advantage: how often each result happens
        print("\n--- Home vs Away Results ---")
        labels = matches["result"].apply(result_label)
        counts = labels.value_counts()
        for label in counts.index:
            percent = counts[label] / len(matches) * 100
            print(f"{label}: {counts[label]} games ({percent:.0f}%)")

        # 4. What kind of games: a category column made with apply()
        print("\n--- Types of Result ---")
        matches["category"] = matches["margin"].apply(margin_category)
        print(matches["category"].value_counts())

        # 5. Goals scored home vs away, per team (filtering with conditions)
        print("\n--- Goals Scored Home vs Away ---")
        for name in standings["Team"]:
            at_home = matches[matches["home_team"] == name]["home_goals"].sum()
            away = matches[matches["away_team"] == name]["away_goals"].sum()
            print(f"{name:<20} home {at_home:>2}   away {away:>2}   total {at_home + away:>2}")

        # 6. Biggest wins: every match with the largest margin
        print("\n--- Biggest Win(s) ---")
        biggest = matches[matches["margin"] == matches["margin"].max()]
        print(biggest[["round", "home_team", "home_goals", "away_goals", "away_team"]])

        # 7. Top scorers: value_counts() counts and orders them for us
        print("\n--- Top 5 Scorers ---")
        print(goals["scorer"].value_counts().head(5))

        # 8. Goals by position and by type
        print("\n--- Goals by Position ---")
        print(goals["position"].value_counts())
        print("\n--- Goals by Type ---")
        print(goals["type"].value_counts())

        # 9. When goals are scored. A few goals have no minute written down,
        #    so we drop just those rows for this part (only a few are missing).
        timed = goals.dropna()
        print(f"\n--- When Goals Are Scored ({len(timed)} of {len(goals)} goals have a minute) ---")
        timed["period"] = timed["minute"].apply(minute_period)
        print(timed["period"].value_counts())

        late_forwards = timed[(timed["minute"] >= 75) & (timed["position"] == "Forward")]
        print(f"Goals by forwards in the last 15 minutes: {len(late_forwards)}")
        set_pieces = goals[(goals["type"] == "Penalty") | (goals["type"] == "Free kick")]
        print(f"Goals from penalties or free kicks: {len(set_pieces)}")

        top_three = list(standings["Team"].iloc[0:3])
        top_three_codes = []
        for team in self.teams.values():
            if team.name in top_three:
                top_three_codes.append(team.code)
        top_goals = goals[goals["team"].isin(top_three_codes)]
        print(f"Share of all goals scored by the top 3 teams: "
              f"{len(top_goals) / len(goals) * 100:.0f}%")

        # 10. Correlation between the standings columns
        print("\n--- Correlation: goals and points ---")
        print(standings[["GF", "GA", "Pts"]].corr())

        # 11. Player ratings (each position has its own formula)
        print("\n--- Top 5 Player Ratings ---")
        players = self.players_dataframe()
        best = sorted(self.players.values(), key=self.player_rating, reverse=True)[:5]
        for player in best:
            print(f"{player.name:<15} {player.POSITION:<11} {self.player_rating(player)}")
        print("\nAverage rating by position:")
        for position in POSITION_CLASSES:
            in_position = players[players["position"] == position]
            print(f"{position:<11} {in_position['rating'].mean():.1f}")
        print()

    def show_charts(self):
        if len(self.matches) == 0:
            print("No matches played yet, so there is nothing to plot.")
            return
        standings = self.standings_dataframe()
        matches = self.matches_dataframe()
        players = self.players_dataframe()
        timed = self.goals_dataframe().dropna()

        standings.plot(kind="scatter", x="GF", y="Pts", title="Goals scored vs points")
        plt.show()
        timed["minute"].plot(kind="hist", title="Minute each goal was scored")
        plt.show()
        matches["total_goals"].plot(kind="box", title="Goals per match")
        plt.show()
        players.boxplot(column="goals", by="position")
        plt.show()

    def export_csv(self):
        self.standings_dataframe().to_csv("standings.csv")
        self.matches_dataframe().to_csv("match_results.csv", index=False)
        self.goals_dataframe().to_csv("goals_clean.csv", index=False)
        return ["standings.csv", "match_results.csv", "goals_clean.csv"]


# ---------------------------------------------------------------------
# Small helper functions used with sorted() and apply()
# ---------------------------------------------------------------------
def overall_tiebreak(team):
    """Used as a sort key: goal difference first, then goals scored."""
    return (team.get_goal_difference(), team.get_goals_for())


def result_label(result):
    if result == "H":
        return "Home win"
    elif result == "A":
        return "Away win"
    return "Draw"


def margin_category(margin):
    if margin == 0:
        return "Draw"
    elif margin == 1:
        return "Close win (1 goal)"
    elif margin == 2:
        return "Comfortable win (2 goals)"
    return "Big win (3+ goals)"


def minute_period(minute):
    if minute <= 30:
        return "Early (1-30)"
    elif minute <= 60:
        return "Middle (31-60)"
    return "Late (61-90)"


def clean_code(value):
    """' riv1 ' -> 'RIV1' (Lecture 3: string methods)"""
    return str(value).strip().upper()


# ---------------------------------------------------------------------
# Reading and cleaning the goal log (Pandas lecture)
# ---------------------------------------------------------------------
def read_goal_log():
    """Reads goal_log.csv. If it isn't next to the program (e.g. in Colab),
    reads it straight from the GitHub repository instead."""
    try:
        return pd.read_csv(GOAL_LOG_FILE)
    except FileNotFoundError:
        print(f"{GOAL_LOG_FILE} not found here, reading it from GitHub...")
        return pd.read_csv(GOAL_LOG_URL)


def clean_goal_log(raw, show_steps=False):
    """Fixes the mistakes in the goal log and returns a clean copy.
    With show_steps=True it prints each step so you can see what changed."""
    goals = raw

    if show_steps:
        print("\n========== Cleaning goal_log.csv ==========")
        print("\nFirst rows as recorded:")
        print(goals.head())
        print("\nColumns, types and missing values:")
        goals.info()
        print(f"\nShape before cleaning (rows, columns): {goals.shape}")

    # 1. Rename the messy column names
    goals.rename(columns={"Match #": "match", "Team": "team", "Scorer ID": "scorer_id",
                          "Minute": "minute", "Goal Type": "type"}, inplace=True)

    # 2. Tidy the IDs, e.g. ' riv1 ' -> 'RIV1'
    goals["scorer_id"] = goals["scorer_id"].apply(clean_code)
    goals["team"] = goals["team"].apply(clean_code)

    # 3. Remove rows entered twice. Without this, a match would have one
    #    more scorer than goals and record_match() would reject it.
    before = goals.shape[0]
    goals.drop_duplicates(inplace=True)
    removed = before - goals.shape[0]

    # 4. Missing values. A blank goal type means an ordinary open-play goal,
    #    so we fill it in. A blank minute means nobody wrote it down; we keep
    #    those goals (they still count) and drop them only for the timing part.
    missing = goals.isnull().sum()
    goals["type"] = goals["type"].fillna("Open play")

    # every goal must still have a scorer
    assert goals["scorer_id"].isnull().sum() == 0, "a goal has no scorer"

    if show_steps:
        print("\nAfter renaming the columns and tidying the IDs:")
        print(goals.head())
        print(f"\nDuplicate rows removed: {removed}")
        print("\nMissing values per column (before filling):")
        print(missing)
        print("\nBlank goal types were filled with 'Open play'; "
              f"{missing['minute']} goals have no minute and are kept.")
        print(f"\nShape after cleaning (rows, columns): {goals.shape}")
        print("\nSummary of goal minutes:")
        print(goals["minute"].describe())
    return goals


# ---------------------------------------------------------------------
# Sample data, so the standings have something to show on the first run
# ---------------------------------------------------------------------
def load_sample_data(league):
    teams = [("RIV", "Riverside FC"), ("NOR", "Northgate United"),
             ("HAR", "Harbor City"), ("EAS", "Eastwood Rovers"),
             ("WES", "Westbrook Athletic"), ("SUM", "Summit Town")]
    for code, name in teams:
        league.add_team(code, name)

    # 5 players per team: ID, name, position
    players = {
        "RIV": [("RIV1", "Marco Silva", "Forward"), ("RIV2", "Ben Carter", "Midfielder"),
                ("RIV3", "Leo Grant", "Midfielder"), ("RIV4", "Sam Okafor", "Defender"),
                ("RIV5", "Alex Brandt", "Goalkeeper")],
        "NOR": [("NOR1", "Jake Moreno", "Forward"), ("NOR2", "Eli Novak", "Midfielder"),
                ("NOR3", "Ryan Hughes", "Midfielder"), ("NOR4", "Tom Fischer", "Defender"),
                ("NOR5", "Hugo Lemaire", "Goalkeeper")],
        "HAR": [("HAR1", "Diego Ramos", "Forward"), ("HAR2", "Chris Bell", "Midfielder"),
                ("HAR3", "Omar Haddad", "Midfielder"), ("HAR4", "Nick Walsh", "Defender"),
                ("HAR5", "Ivan Petrov", "Goalkeeper")],
        "EAS": [("EAS1", "Luca Romano", "Forward"), ("EAS2", "Adam Price", "Midfielder"),
                ("EAS3", "Kofi Mensah", "Midfielder"), ("EAS4", "Josh Reid", "Defender"),
                ("EAS5", "Felix Wagner", "Goalkeeper")],
        "WES": [("WES1", "Andre Costa", "Forward"), ("WES2", "Dan Murphy", "Midfielder"),
                ("WES3", "Yuki Tanaka", "Midfielder"), ("WES4", "Matt Cole", "Defender"),
                ("WES5", "Noah Byrne", "Goalkeeper")],
        "SUM": [("SUM1", "Victor Lind", "Forward"), ("SUM2", "Owen Shaw", "Midfielder"),
                ("SUM3", "Raj Mehta", "Midfielder"), ("SUM4", "Pete Doyle", "Defender"),
                ("SUM5", "Carlos Vega", "Goalkeeper")],
    }
    for team_code, roster in players.items():
        for player_id, name, position in roster:
            league.add_player(player_id, name, position, team_code)

    # 5 rounds where every team plays every other team once:
    # (home, away, home goals, away goals), in the order they were played
    results = [
        ("RIV", "NOR", 2, 1), ("HAR", "EAS", 0, 0), ("WES", "SUM", 3, 1),
        ("NOR", "HAR", 1, 1), ("EAS", "WES", 2, 3), ("SUM", "RIV", 0, 2),
        ("RIV", "HAR", 1, 1), ("NOR", "WES", 2, 0), ("EAS", "SUM", 1, 0),
        ("WES", "RIV", 1, 2), ("HAR", "SUM", 3, 1), ("EAS", "NOR", 0, 2),
        ("RIV", "EAS", 4, 0), ("SUM", "NOR", 2, 2), ("HAR", "WES", 1, 2),
    ]

    # who scored each goal comes from the cleaned goal log
    goal_log = clean_goal_log(read_goal_log())

    for number, (home, away, home_goals, away_goals) in enumerate(results, start=1):
        league.record_match(home, away, home_goals, away_goals,
                            scorers_from_log(goal_log, number, home),
                            scorers_from_log(goal_log, number, away))


def scorers_from_log(goal_log, match_number, team_code):
    """Finds one team's goals in one match, as (player_id, minute, type) tuples."""
    rows = goal_log[(goal_log["match"] == match_number) & (goal_log["team"] == team_code)]
    scorers = []
    for i in range(len(rows)):
        row = rows.iloc[i]
        scorers.append((row["scorer_id"], row["minute"], row["type"]))
    return scorers


# ---------------------------------------------------------------------
# Helpers for safe user input
# ---------------------------------------------------------------------
def ask_code(prompt):
    """Reads an ID like 'riv' and cleans it up to 'RIV'."""
    return clean_code(input(prompt))


def ask_int(prompt, minimum=0, maximum=None):
    """Keeps asking until the user types a whole number in the allowed range."""
    while True:
        answer = input(prompt).strip()
        try:
            number = int(answer)
        except ValueError:
            print("That's not a whole number, try again.")
        else:
            if number < minimum:
                print(f"Please enter a number of at least {minimum}.")
            elif maximum is not None and number > maximum:
                print(f"Please enter a number no bigger than {maximum}.")
            else:
                return number


def ask_minute(prompt):
    """Like ask_int, but pressing Enter means 'not known' (returns None)."""
    while True:
        answer = input(prompt).strip()
        if answer == "":
            return None
        try:
            minute = int(answer)
        except ValueError:
            print("Type the minute as a number, or press Enter to skip.")
        else:
            if 1 <= minute <= 120:
                return minute
            print("The minute must be between 1 and 120.")


GOAL_TYPES = {"": "Open play", "P": "Penalty", "H": "Header", "F": "Free kick"}


def ask_goal_type(prompt):
    while True:
        answer = input(prompt).strip().upper()
        if answer in GOAL_TYPES:
            return GOAL_TYPES[answer]
        print("Press Enter for open play, or type P, H or F.")


def ask_scorers(team, goals):
    """Asks who scored each goal, when, and how. Returns (id, minute, type) tuples."""
    scorers = []
    if goals > 0:
        print(f"{team.name} players:")
        for player in team.players:
            print(f"  [{player.player_id}] {player.name} ({player.POSITION})")
    for number in range(1, goals + 1):
        player_id = ask_code(f"Who scored {team.name}'s goal #{number}? Player ID: ")
        minute = ask_minute("  Minute (Enter if not known): ")
        goal_type = ask_goal_type("  Type (Enter = open play, P = penalty, H = header, F = free kick): ")
        scorers.append((player_id, minute, goal_type))
    return scorers


# ---------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------
MENU = """
===== League Menu =====
1. View standings
2. View teams and players
3. View match results
4. Record a match result
5. Add a team
6. Add a player
7. Show how the goal log was cleaned
8. Show season report
9. Show charts
10. Save standings and results to CSV
0. Quit
"""


def main():
    league = League("Metro Soccer League")
    load_sample_data(league)
    print(f"Welcome to the {league.name}! Sample season data has been loaded.")

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                league.print_standings()

            elif choice == "2":
                for team in league.teams.values():
                    print(team)
                    for player in team.players:
                        print(f"{player}, rating {league.player_rating(player)}")

            elif choice == "3":
                for match in league.matches:
                    print(match)

            elif choice == "4":
                home_code = ask_code("Home team code: ")
                away_code = ask_code("Away team code: ")
                home, away = league.check_fixture(home_code, away_code)
                home_goals = ask_int(f"Goals scored by {home.name}: ")
                away_goals = ask_int(f"Goals scored by {away.name}: ")
                home_scorers = ask_scorers(home, home_goals)
                away_scorers = ask_scorers(away, away_goals)
                match = league.record_match(home.code, away.code, home_goals,
                                            away_goals, home_scorers, away_scorers)
                print("Result saved:", match)

            elif choice == "5":
                code = ask_code("New team code (3 letters, e.g. LAK): ")
                name = input("Team name: ").strip()
                league.add_team(code, name)
                print(f"Added {name}.")

            elif choice == "6":
                team_code = ask_code("Team code: ")
                league.find_team(team_code)       # check the team exists first
                player_id = ask_code("New player ID (e.g. RIV6): ")
                name = input("Player name: ").strip()
                position = input("Position (Forward/Midfielder/Defender/Goalkeeper): ").strip().title()
                league.add_player(player_id, name, position, team_code)
                print(f"Added {name}.")

            elif choice == "7":
                clean_goal_log(read_goal_log(), show_steps=True)

            elif choice == "8":
                league.print_report()

            elif choice == "9":
                league.show_charts()

            elif choice == "10":
                files = league.export_csv()
                print("Saved:", ", ".join(files))

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Please choose a number from the menu.")

        except LeagueError as error:
            # a rule was broken (e.g. unknown team): show the message, keep running
            print("Sorry:", error)


if __name__ == "__main__":
    main()
