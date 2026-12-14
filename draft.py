# draft.py: core Fearless Draft logic

import json
from pathlib import Path

DATA_FILE = Path(__file__).parent / "champions.json"

with open(DATA_FILE, encoding="utf-8") as f:
    CHAMPIONS = json.load(f)

class Series:
    def __init__(self, best_of=3, lock_both_teams=True):
        self.best_of = best_of
        self.lock_both_teams = lock_both_teams  # rules vary by tournament
        self.games = []  # each game: {"team_a": [...], "team_b": [...]}
        self.pools = {"team_a": set(), "team_b": set()}

    def set_pool(self, team, names):
        if not set(names) <= set(CHAMPIONS):
            raise ValueError("Unknown champion name")
        self.pools[team] = set(names)

    def pool_available(self, team="team_a", role=None):
        return [name for name in self.available(team, role)
                if name in self.pools[team]]
    
    def locked(self, team="team_a"):
        locked = set()
        for game in self.games:
            locked.update(game[team])
            if self.lock_both_teams:
                other = "team_b" if team == "team_a" else "team_a"
                locked.update(game[other])
        return locked

    def available(self, team="team_a", role=None, current_bans=()):
        blocked = self.locked(team) | set(current_bans)
        return [name for name, roles in CHAMPIONS.items()
                if name not in blocked and (role is None or role in roles)]

    def summary(self, team="team_a"):
        total = len(CHAMPIONS)
        locked = len(self.locked(team))
        return {"total": total, "locked": locked, "available": total - locked}

    def record_game(self, team_a_picks, team_b_picks):
        if len(self.games) >= self.best_of:
            raise ValueError("Series is already finished")
        if len(team_a_picks) != 5 or len(team_b_picks) != 5:
            raise ValueError("Each team must pick exactly 5 champions")
        known = set(CHAMPIONS)
        if not set(team_a_picks) <= known or not set(team_b_picks) <= known:
            raise ValueError("Unknown champion name")
        if len(team_a_picks) != len(set(team_a_picks)) or len(team_b_picks) != len(set(team_b_picks)):
            raise ValueError("A team cannot pick the same champion twice")
        locked = self.locked()
        if (set(team_a_picks) | set(team_b_picks)) & locked:
            raise ValueError("Some champions are already locked from earlier games")
        if set(team_a_picks) & set(team_b_picks):
            raise ValueError("A champion cannot be picked by both teams in the same game")
        self.games.append({"team_a": team_a_picks, "team_b": team_b_picks})

    def save(self, path):
        data = {
            "best_of": self.best_of,                  # how many games the series has
            "lock_both_teams": self.lock_both_teams,  # the rule setting
            "games": self.games,                      # every recorded game
            # JSON can't store sets, so turn each pool into a sorted list
            "pools": {team: sorted(pool) for team, pool in self.pools.items()},
        }
        with open(path, "w", encoding="utf-8") as f:  # "w" = write mode
            json.dump(data, f)                        # write the dictionary as JSON

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:       # default mode is read
            data = json.load(f)                       # read the JSON back into a dict
        s = cls(data["best_of"], data["lock_both_teams"])  # build a new Series
        s.games = data["games"]                       # restore the games
        # Restore pools, turning each list back into a set.
        # .get("pools", {}) means older files without pools still load
        for team, names in data.get("pools", {}).items():
            s.pools[team] = set(names)
        return s                                      # hand the finished series back   