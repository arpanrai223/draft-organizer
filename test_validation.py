import unittest
from draft import Series
import tempfile
from pathlib import Path

class TestRecordGame(unittest.TestCase):

    #What it does: it records a valid game and checks that exactly one game was saved.
    #What it's for: it proves good input is accepted. Without it, code that rejects everything would pass all the other tests.
    def test_rejects_wrong_number_of_picks(self):
        s = Series()
        with self.assertRaises(ValueError):
            s.record_game(["Aatrox", "Vi"], ["Camille", "Ahri", "Jinx", "Lulu", "Ornn"])
        self.assertEqual(len(s.games), 0)

    def test_accepts_valid_game(self):
        s = Series()
        s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
                      ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        self.assertEqual(len(s.games), 1)

    def test_rejects_unknown_champion(self):
        s = Series()
        with self.assertRaises(ValueError):
            s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Banana"],
                          ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        self.assertEqual(len(s.games), 0)

    def test_rejects_duplicate_on_same_team(self):
        s = Series()
        with self.assertRaises(ValueError):
            s.record_game(["Aatrox", "Aatrox", "Ahri", "Jinx", "Thresh"],
                          ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        self.assertEqual(len(s.games), 0)

    def test_rejects_locked_champion(self):
        s = Series()
        s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
                      ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        with self.assertRaises(ValueError):
            s.record_game(["Aatrox", "Sejuani", "Azir", "Ezreal", "Lulu"],
                          ["Ornn", "Vi", "Ahri", "Jinx", "Nautilus"])
        self.assertEqual(len(s.games), 1)

    def test_rejects_same_champion_on_both_teams(self):
        s = Series()
        with self.assertRaises(ValueError):
            s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
                          ["Aatrox", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        self.assertEqual(len(s.games), 0)


class TestSaveLoad(unittest.TestCase):
    # What it does: it saves a series to a temporary file, loads it back into a new object, 
    # and checks that the games and best_of match. The temporary folder is deleted afterwards,
    # so nothing is left behind.
    def test_save_then_load_keeps_games(self):
        s = Series(best_of=5)
        s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
                      ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "series.json"
            s.save(path)
            loaded = Series.load(path)
        self.assertEqual(loaded.games, s.games)
        self.assertEqual(loaded.best_of, 5)

    def test_pools_survive_save_and_load(self):
        # Make a new, empty series
        s = Series()

        # Give Team A a pool of two champions
        s.set_pool("team_a", ["Aatrox", "Ahri"])

        # Make a throwaway folder that is deleted automatically afterwards,
        # so the test never leaves files behind
        with tempfile.TemporaryDirectory() as folder:
            # Build the full path of the file we will save to
            path = Path(folder) / "series.json"

            # Save the series to disk
            s.save(path)

            # Read it back into a brand-new Series object
            loaded = Series.load(path)

        # The pool must come back unchanged. We compare with a set
        # because pools are stored as sets
        self.assertEqual(loaded.pools["team_a"], {"Aatrox", "Ahri"})

class TestPools(unittest.TestCase):

    def test_pool_available_excludes_locked(self):
        s = Series()
        s.set_pool("team_a", ["Aatrox", "Ahri", "Azir"])
        s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
                      ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
        self.assertEqual(s.pool_available("team_a"), ["Azir"])

    def test_set_pool_rejects_unknown_champion(self):
        s = Series()
        with self.assertRaises(ValueError):
            s.set_pool("team_a", ["Aatrox", "Banana"])


if __name__ == "__main__":
    unittest.main()