# Fun Games · Party Pack 01

**English** · [Русский](README.ru.md)

Five party games and three utilities for [Fun](https://github.com/Danko118/Fun) 1.0.0. Pack version 0.2.0 by Danko118, developed with AI assistance.

## Install

1. Export results and stop Fun.
2. Copy your chosen folders from `games/` into Fun's `games/`. Check for `games/fuse/game.py` after copying. Back up existing modules before replacing them.
3. Run `start.bat validate` or `sh start.sh validate` from the Fun root and start Fun normally. No client rebuild required.

Only install trusted modules. They run code on the server and in the browser.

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

The game screen follows the Fun language. Catalog labels and rules are bilingual. Four modules ship editable environments in environments/party/data.json. Rows contain Russian and English text, plus a second pair for the award in crown.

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

For a family installation omit the two `environments/after_dark` folders. When upgrading, back up any custom content, install both updated games and move the obsolete `punchline_18` and `crown_18` folders outside `games/`. Restart Fun.
