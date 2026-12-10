from draft import Series

s = Series(best_of=3)
s.record_game(["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
              ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"])
print(s.summary())
print(s.available(role="mid"))