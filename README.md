# Fun Games · Party Packs 01–03

**English** · [Русский](README.ru.md)

Fifteen party games and three utilities for [Fun](https://github.com/Danko118/Fun) 1.0.0. Pack version 0.4.1 by Danko118, developed with AI assistance.

## Install

1. Export results and stop Fun.
2. Copy your chosen folders from `games/` into Fun's `games/`. Check for `games/fuse/game.py` after copying. Back up existing modules before replacing them.
3. Run `start.bat validate` or `sh start.sh validate` from the Fun root and start Fun normally. No client rebuild required.

Only install trusted modules. They run code on the server and in the browser.

## Party Pack 03 · Cards

| | Rules | Players |
| --- | --- | --- |
| <img width="112" src="games/poker/assets/cover.svg" alt=""> | [Texas Hold’em](games/poker/rules.md) | 2–6 |
| <img width="112" src="games/durak/assets/cover.svg" alt=""> | [Durak · Throw-in or transfer · 36/52 cards](games/durak/rules.md) | 2–6 |

Both games use Fun 1.0.0's shared deck. TV shows the table. Hands stay private until showdown. Hold’em uses play chips. For four players try six hands with 200 starting chips each. Durak highlights playable cards. Reloading restores your hand while the clock keeps running.

## Party Pack 02

For four players, try Tough Choice first, then Who Said It? and two teams of two in One Minute. In Shelter there are only two seats for the whole group.

| | Rules | Players |
| --- | --- | --- |
| <img width="112" src="games/decoy/assets/cover.svg" alt=""> | [Odd Word](games/decoy/rules.md) | 3–12 |
| <img width="112" src="games/fork/assets/cover.svg" alt=""> | [Tough Choice](games/fork/rules.md) | 3–32 |
| <img width="112" src="games/never/assets/cover.svg" alt=""> | [Never Have I Ever](games/never/rules.md) | 2–32 |
| <img width="112" src="games/whosaid/assets/cover.svg" alt=""> | [Who Said It?](games/whosaid/rules.md) | 3–16 |
| <img width="112" src="games/describe/assets/cover.svg" alt=""> | [One Minute](games/describe/rules.md) | 4–20 |
| <img width="112" src="games/reflex/assets/cover.svg" alt=""> | [Quick Release](games/reflex/rules.md) | 2–16 |
| <img width="112" src="games/dare/assets/cover.svg" alt=""> | [Truth or Dare](games/dare/rules.md) | 2–16 |
| <img width="112" src="games/shelter/assets/cover.svg" alt=""> | [Shelter: Last Two](games/shelter/rules.md) | 4–12 |

The standard pack is the default. All games in this release except Quick Release and Shelter include an optional 18+ After Dark pack. Check the Show names setting before playing Never Have I Ever. Players can pass. Who Said It? reveals authors after voting.

## Party Pack 01

| | Rules | Players |
| --- | --- | --- |
| <img width="112" src="games/fuse/assets/cover.svg" alt=""> | [Pass the Bomb](games/fuse/rules.md) | 2–16 |
| <img width="112" src="games/spy/assets/cover.svg" alt=""> | [Spot the Spy](games/spy/rules.md) | 3–16 |
| <img width="112" src="games/punchline/assets/cover.svg" alt=""> | [Punchline](games/punchline/rules.md) | 3–16 |
| <img width="112" src="games/relayink/assets/cover.svg" alt=""> | [Ink Relay](games/relayink/rules.md) | 4–12 |
| <img width="112" src="games/crown/assets/cover.svg" alt=""> | [Party Royalty](games/crown/rules.md) | 3–32 |
| <img width="112" src="games/fun_dice/assets/cover.svg" alt=""> | [Dice](games/fun_dice/rules.md) | 1–32 |
| <img width="112" src="games/wheel/assets/cover.svg" alt=""> | [Lucky Wheel](games/wheel/rules.md) | 1–32 |
| <img width="112" src="games/teams/assets/cover.svg" alt=""> | [Team Shuffle](games/teams/rules.md) | 2–64 |

The game screen follows the Fun language. Catalog labels and rules are bilingual. Eleven modules ship editable environments in environments/party/data.json. Rows contain Russian and English text, plus a second pair for the award in crown.

Disconnects keep the seat and timers running. Only submitted moves survive reload. A permanent departure or kick ends the game with the points already earned. Tools leave session scores unchanged.

## Tests

Use the Fun Python environment. For browser tests install Chrome and run npm ci in Fun/frontend. From this repository in PowerShell, adjust the path to your copy of Fun.

```powershell
$fun = 'D:\projects\fun_backend_mvp_v0_1_1'
$env:PYTHONPATH = $fun
$env:NODE_PATH = "$fun\frontend\node_modules"
& "$fun\.venv\Scripts\python.exe" -B -m unittest discover -s tests
& "$fun\.venv\Scripts\python.exe" -B tests/browser.py
```

The browser harness adapts the Fun 1.0.0 scenario tests. It uses a temporary library and a loopback server.

[PolyForm Noncommercial 1.0.0](LICENSE)

## Optional 18+ packs

[Punchline](games/punchline/rules.md) and [Party Royalty](games/crown/rules.md) default to Party. Select **18+ После полуночи / After Dark** before starting for explicit humor and strong language. Everyone including TV viewers can see public prompts. The badge does not check age.

For a family installation omit all `environments/after_dark` folders. When upgrading, back up any custom content, install both updated games and move the obsolete `punchline_18` and `crown_18` folders outside `games/`. Restart Fun.
