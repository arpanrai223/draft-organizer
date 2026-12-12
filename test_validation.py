import unittest
from draft import Series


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
if __name__ == "__main__":
    unittest.main()