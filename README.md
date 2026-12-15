# Fearless Draft Organizer

A web tool that helps League of Legends coaching staff plan a **Fearless Draft** series. It tracks which champions have been played, locks them for the rest of the series automatically, and shows what is still available overall and per role.

Built for the **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026**, Category 2 (League of Legends: Macro Scouting & Draft Management), as a Modular Draft Organizer supporting Fearless Draft rules.

## Contents

1. [The problem](#the-problem)
2. [Features](#features)
3. [How to run](#how-to-run)
4. [Run the tests](#run-the-tests)
5. [Project structure](#project-structure)
6. [System design](#system-design)
7. [Roadmap](#roadmap)
8. [Known limitations](#known-limitations)
9. [Tools used](#tools-used)
10. [License and disclaimer](#license)

## The problem

In a Fearless Draft series (for example best-of-3 or best-of-5), a champion played in an earlier game cannot be picked again later in the same series. Coaches usually track this in spreadsheets, which is slow and easy to get wrong, especially as more champions become unavailable in later games.

This tool replaces that spreadsheet. A coach records each game's picks, and the tool immediately shows how many champions are locked, how many are still available, and how many remain in each role, so the team can see when a role is running out of options.

## Features

Working today:

- Record each game's picks for a best-of-N series
- Champions are locked automatically after they are played (Fearless Draft rule)
- Dashboard with total, locked and available champion counts
- Availability broken down by role (top, jungle, mid, bottom, support)
- Input validation with clear error messages:
  - exactly 5 picks per team
  - only known champions
  - no duplicate champion within a team
  - no champion on both teams in the same game
  - no champion that is already locked from an earlier game
- A rejected game is never saved, so the series cannot be corrupted by bad input
- The series is saved to disk and restored when the app restarts
- Champion pools per team in the logic layer: the champions a team is comfortable playing, and which of them are still available
- The "lock for both teams" rule is a setting, because tournament rules differ

Planned features are listed in the [Roadmap](#roadmap).

## How to run

You need Python 3.10 or newer.

1. Clone the repository:
   ```
   git clone https://github.com/arpanrai223/draft-organizer.git
   cd draft-organizer
   ```
2. Create and activate a virtual environment.

   Windows (PowerShell):
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   macOS / Linux:
   ```
   python -m venv .venv
   source .venv/bin/activate
   ```
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Start the app:
   ```
   streamlit run app.py
   ```
   It opens in your browser, usually at `http://localhost:8501`.

## Run the tests

```
python test_validation.py
```

The tests use Python's built-in `unittest`, so nothing extra needs to be installed. They cover input validation, saving and loading a series, and champion pools.

## Project structure

```
draft-organizer/
├── app.py               # Streamlit dashboard (presentation layer)
├── draft.py             # Draft logic: Series class, rules, persistence (domain layer)
├── champions.json       # Champion names and roles (data)
├── test_validation.py   # Unit tests for the domain layer
├── requirements.txt     # Pinned dependencies
├── README.md
├── LICENSE
├── .gitignore
├── .idea/               # JetBrains project settings
└── series.json          # Created at runtime; ignored by Git
```

| File | Purpose |
|---|---|
| `draft.py` | All draft rules: series state, locking, availability, validation, pools, save and load. Contains no UI code. |
| `app.py` | The Streamlit dashboard. It displays the logic and passes user input to it. |
| `champions.json` | Champion names and roles. Kept separate from the code so the data can change without code changes. |
| `test_validation.py` | Unit tests for the logic. |
| `requirements.txt` | Pinned dependencies so installs are repeatable. |
| `series.json` | The saved series, written at runtime. It is generated data, so it is not committed. |

## System design

### Overview

The app has three parts: a presentation layer, a domain layer, and file-based storage. The interface never contains rules. It asks the domain layer to do things and shows the result or the error.

```mermaid
flowchart LR
    Coach([Coach]) --> UI["app.py<br/>Streamlit dashboard"]
    UI -- "record_game, available, summary" --> Logic["draft.py<br/>Series (domain logic)"]
    Logic -- "reads at startup" --> Champs[("champions.json")]
    UI -- "save / load" --> Store[("series.json")]
    Logic -. "serializes to / from" .-> Store
```

### Recording a game

All validation lives in the domain layer. A game is only saved after every rule passes, so a rejected request leaves the series unchanged.

```mermaid
sequenceDiagram
    participant C as Coach
    participant U as app.py
    participant S as Series (draft.py)
    participant F as series.json
    C->>U: Pick 5 champions per team, click Save game
    U->>S: record_game(team_a, team_b)
    S->>S: Run all validation rules
    alt a rule fails
        S-->>U: ValueError with a clear message
        U-->>C: Show the error, nothing is saved
    else all rules pass
        S->>S: Append the game
        U->>F: save()
        U-->>C: Redraw the dashboard with new counts
    end
```

### Champion states

```mermaid
stateDiagram-v2
    [*] --> Available
    Available --> Locked: played in a game of the series
    Available --> Banned: banned in the current game
    Banned --> Available: next game starts
    Locked --> [*]: series ends
```

Locked champions stay locked for the rest of the series. Bans apply to one game only. Bans are supported in the logic layer (`current_bans`) but are not yet available in the dashboard.

### Data model

`champions.json` maps each champion to the roles it can play:

```json
{
  "Ahri": ["mid"],
  "Thresh": ["support"]
}
```

`series.json` stores everything needed to restore a series:

```json
{
  "best_of": 3,
  "lock_both_teams": true,
  "games": [
    {
      "team_a": ["Aatrox", "Lee Sin", "Ahri", "Jinx", "Thresh"],
      "team_b": ["Camille", "Vi", "Syndra", "Kai'Sa", "Nautilus"]
    }
  ],
  "pools": {
    "team_a": ["Ahri", "Aatrox"],
    "team_b": []
  }
}
```

Pools are sets in memory and sorted lists on disk, because JSON has no set type. Files saved before pools existed still load, because the loader uses a default for missing keys.

### The `Series` class

| Method | What it does |
|---|---|
| `record_game(team_a, team_b)` | Validates and records one game. Raises `ValueError` with a clear message on bad input. |
| `locked(team)` | Returns the set of champions locked by earlier games. |
| `available(team, role, current_bans)` | Returns the champions that can still be picked, optionally filtered by role. |
| `summary(team)` | Returns total, locked and available counts. |
| `set_pool(team, names)` | Sets a team's champion pool after checking every name. |
| `pool_available(team, role)` | Returns champions that are both available and in the team's pool. |
| `save(path)` / `Series.load(path)` | Write the series to JSON and read it back. |

### Design decisions

| Decision | Reason |
|---|---|
| Rules live in `draft.py`, not in the UI | Rules can be tested without a browser, and one source of truth avoids rules drifting apart. |
| Validate first, change state last | A rejected request must never leave half-saved data behind. |
| Sets for locked champions and pools | Duplicates are impossible, and membership checks are fast. |
| Champion data in JSON, not in code | The roster changes every patch, and data should change without code changes. |
| `lock_both_teams` is a setting | Tournaments differ on whether a champion is locked for one team or both. |
| Pinned dependencies | Installs stay repeatable even if a library changes later. |
| Test-first development | Each rule began as a failing test, so the tests prove the rules are enforced. |
| Plain JSON files for storage | The simplest thing that works for a single user. See [Known limitations](#known-limitations). |

## Roadmap

### Phase 1: Core (done)

- [x] Series model with Fearless locking
- [x] Dashboard with counts overall and per role
- [x] Input validation with tests
- [x] Save and load a series
- [x] Champion pools in the logic layer, with tests
- [x] Public repository, license, README

### Phase 2: Complete the product (next)

- [ ] Show champion pools in the dashboard, with an "available and in your pool" count per role and a warning when a role has none left
- [ ] Pools for both teams in the interface, and saved with the series (already supported in the logic layer)
- [ ] Load the full champion roster from Riot's Data Dragon instead of the 15-champion sample
- [ ] A role mapping for the full roster, since Data Dragon gives classes rather than lanes
- [ ] Ban entry for the current game in the dashboard
- [ ] Undo the last recorded game
- [ ] Champion grid with locked and available states shown visually
- [ ] Continuous integration: run the tests automatically on every push (GitHub Actions)

### Phase 3: Deploy

- [ ] Deploy a public demo (for example Streamlit Community Cloud)
- [ ] Per-user storage, so visitors do not share one save file (session storage or a small database such as SQLite)
- [ ] Manage multiple series, not just one

### Phase 4: Scouting and recommendations (stretch)

- [ ] Optional GRID data: opponent pick and ban tendencies from historical matches
- [ ] Draft suggestions based on pool, locked champions and role needs
- [ ] Export a series summary for the coaching staff

### Phase 5: Submission

- [ ] Dashboard screenshots in this README
- [ ] Fill in the "Tools used" section
- [ ] Demo video of up to 3 minutes
- [ ] Text description and methodology write-up
- [ ] Optional bonus: short write-up of how JetBrains tools and AI agents helped the build

## Known limitations

- The champion list is currently a small sample (15 champions), not the full roster.
- Saving uses a single local file, so it suits one user on one machine. A hosted version needs per-user storage.
- Roles come from a hand-made file, because Data Dragon provides champion classes rather than lane roles.
- The dashboard does not yet expose pools or bans, although the logic layer supports both.

## How it was built

- Test-driven: each validation rule started as a failing test, then the code was written to make it pass.
- Rules are checked before any state changes, so a rejected request leaves the series unchanged.
- Data is stored in a JSON file and loaded at startup, rather than hardcoded.
- Small, focused commits with descriptive messages.

## Tools used

<!-- TODO: fill in honestly once done. Name each JetBrains tool you actually used
     (for example PyCharm, Junie, Air) and what each one did in this project. -->

## License

MIT. See [LICENSE](LICENSE).

## Disclaimer

Fearless Draft Organizer is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.