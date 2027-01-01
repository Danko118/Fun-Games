<p align="center">
  <img src="docs/brand/fun.svg" width="220" alt="Fun">
  <br>
  <img src="docs/brand/ai-en.svg" alt="Developed with AI">
</p>

# Fun-Games

**English** · [Русский](README.ru.md)

**15 games and 3 tools for [Fun](https://github.com/Danko118/Fun)** · Library 0.4.1 · Tested with Fun 1.0.0

Host a game night on your Wi-Fi. Friends scan a QR code and play in their phone browsers. Put the shared table on a TV while each player keeps their cards, prompts or role on their own screen.

This repository contains the games. [Fun](https://github.com/Danko118/Fun) runs the server, lobby and scoreboard. Once installed, the games work offline.

[Install](#install) · [Games](#games) · [Tools](#tools) · [Content packs](#content-packs) · [Tests](#tests)

## Install

1. Set up [Fun](https://github.com/Danko118/Fun#quick-start) on the host. Download this repository via **Code → Download ZIP** and extract it.
2. If Fun is running, save your results and stop the server. Back up any customized modules before replacing them.
3. Copy the folders you want from this repository’s `games/` into Fun’s `games/`. For a family installation, leave out every `environments/after_dark/` folder. Only install trusted modules. Validation imports Python code.
4. From the Fun root, run the check below. Start the server once validation passes. The prebuilt client loads the modules without a rebuild.

| Platform | Validate | Start |
| --- | --- | --- |
| Windows PowerShell | `.\start.bat validate` | `.\start.bat` |
| Linux, macOS, Termux | `sh start.sh validate` | `sh start.sh` |

For example, installing just Durak should give you `Fun/games/durak/game.py` and `Fun/games/durak/manifest.json`. Keep the whole `durak/` folder together.

Open the address in the terminal, create a session and choose **Invite friends**. Everyone joins the same Wi-Fi and scans the lobby QR code. A TV is optional.

## Games

**Four players?** Start with Tough Choice, try Who Said It?, then split into pairs for One Minute. For a short poker game, try six hands with 200 chips each.

Select a game name for its rules. **18+** marks an optional adult pack. The standard pack is selected by default.

### Card games · 03

| | Rules | Players | How it works |
| --- | --- | :---: | --- |
| <img src="games/poker/assets/cover.svg" width="84" alt=""> | [Poker · Texas Hold’em](games/poker/rules.md) | 2–6 | Bet play chips, bluff and split side pots at showdown. |
| <img src="games/durak/assets/cover.svg" width="84" alt=""> | [Durak](games/durak/rules.md) | 2–6 | Choose throw-in or transfer rules and a 36- or 52-card deck. |

### Party games · 02

| | Rules | Players | How it works |
| --- | --- | :---: | --- |
| <img src="games/decoy/assets/cover.svg" width="84" alt=""> | [Odd Word](games/decoy/rules.md) · **18+** | 3–12 | Give clues and spot the player whose word is slightly different. |
| <img src="games/fork/assets/cover.svg" width="84" alt=""> | [Tough Choice](games/fork/rules.md) · **18+** | 3–32 | Pick a side, then predict the majority or a tie. |
| <img src="games/never/assets/cover.svg" width="84" alt=""> | [Never Have I Ever](games/never/rules.md) · **18+** | 2–32 | Answer, pass or suggest a statement. Names are hidden by default. |
| <img src="games/whosaid/assets/cover.svg" width="84" alt=""> | [Who Said It?](games/whosaid/rules.md) · **18+** | 3–16 | Match each anonymous answer to a friend. Authors are revealed after the vote. |
| <img src="games/describe/assets/cover.svg" width="84" alt=""> | [One Minute](games/describe/rules.md) · **18+** | 4–20 | Race the clock in two teams. Only the clue giver sees the word. |
| <img src="games/reflex/assets/cover.svg" width="84" alt=""> | [Quick Release](games/reflex/rules.md) | 2–16 | Hold the button through fake signals. Release on green. |
| <img src="games/dare/assets/cover.svg" width="84" alt=""> | [Truth or Dare](games/dare/rules.md) · **18+** | 2–16 | Choose a question or a challenge. You can always pass. |
| <img src="games/shelter/assets/cover.svg" width="84" alt=""> | [Shelter: Last Two](games/shelter/rules.md) | 4–12 | Reveal traits, debate and vote. Only two seats remain. |

### Original pack · 01

| | Rules | Players | How it works |
| --- | --- | :---: | --- |
| <img src="games/fuse/assets/cover.svg" width="84" alt=""> | [Pass the Bomb](games/fuse/rules.md) | 2–16 | Answer aloud and pass the bomb before the hidden timer runs out. |
| <img src="games/spy/assets/cover.svg" width="84" alt=""> | [Spot the Spy](games/spy/rules.md) | 3–16 | Ask questions to find out who doesn’t know the secret location. |
| <img src="games/punchline/assets/cover.svg" width="84" alt=""> | [Punchline](games/punchline/rules.md) · **18+** | 3–16 | Play a card or write your own joke. A rotating judge picks a favorite. |
| <img src="games/relayink/assets/cover.svg" width="84" alt=""> | [Ink Relay](games/relayink/rules.md) | 4–12 | Alternate sketches and captions, then watch the chains unfold on TV. |
| <img src="games/crown/assets/cover.svg" width="84" alt=""> | [Party Royalty](games/crown/rules.md) · **18+** | 3–32 | Vote in secret to award your friends funny titles. |

## Tools

Tools leave the scoreboard and match history unchanged.

| | Rules | Players | How it works |
| --- | --- | :---: | --- |
| <img src="games/fun_dice/assets/cover.svg" width="84" alt=""> | [Dice](games/fun_dice/rules.md) | 1–32 | Roll up to 12 six-sided dice and see the total. |
| <img src="games/wheel/assets/cover.svg" width="84" alt=""> | [Lucky Wheel](games/wheel/rules.md) | 1–32 | Pick a player or enter your own list of options. |
| <img src="games/teams/assets/cover.svg" width="84" alt=""> | [Team Shuffle](games/teams/rules.md) | 2–64 | Split the group into up to 16 balanced teams. |

## Content packs

Eight games include **18+ После полуночи / After Dark**, with explicit humor and strong language. The host chooses a pack before starting. Public questions and answers can appear on TV. The label does not verify age. If you also want to remove adult packs from an existing installation, move the `after_dark/` directories outside Fun before restarting.

- **Make your own pack.** Copy a game's `environments/party/` folder to a new folder such as `environments/friends/`. Change the copy’s `id` to `friends` and give it a new `name` in its manifest. Keep `game_id` and `format_version` unchanged. Edit `data.json` using the same structure, validate and restart. [Example pack](games/fork/environments/party/)
- **Coming from the standalone adult editions?** Back up custom content and move `punchline_18` and `crown_18` outside Fun’s `games/`. The current versions of Punchline and Party Royalty offer those packs in game settings.

## During play

- **Language.** Game screens follow the language selected in Fun. Rules and catalog entries include English and Russian.
- **Reconnects.** Reloading restores submitted moves and your hand. Timers keep running. Unsent drafts can be lost. Leaving permanently or being removed ends the current game. Poker and Durak award no points in that case.
- **Privacy.** Never Have I Ever can show names if the host enables it. Who Said It? reveals authors after voting. In poker, folded cards stay hidden at showdown.

## Tests

<details>
<summary>Run the Python suite and browser scenarios</summary>

These commands assume sibling folders named `Fun` and `Fun-Games`. Run the Fun launcher once to create its Python environment. For browser tests, install Chrome and Node.js and run `npm ci` in `Fun/frontend`. Run the following from the root of Fun-Games.

**Windows PowerShell**

```powershell
$fun = (Resolve-Path ../Fun).Path
$env:PYTHONPATH = $fun
$env:NODE_PATH = "$fun\frontend\node_modules"
& "$fun\.venv\Scripts\python.exe" -B -m unittest discover -s tests
& "$fun\.venv\Scripts\python.exe" -B tests/browser.py
```

**Linux / macOS**

```sh
fun="$(cd ../Fun && pwd)"
export PYTHONPATH="$fun"
export NODE_PATH="$fun/frontend/node_modules"
"$fun/.venv/bin/python" -B -m unittest discover -s tests
"$fun/.venv/bin/python" -B tests/browser.py
```

The browser test starts a local server with a temporary library, four players and a TV view. It leaves installed games untouched.

</details>

## Credits and license

[Danko118](https://github.com/Danko118) · [PolyForm Noncommercial 1.0.0](LICENSE)
