# Board games curricula

The `boardgames` backend's curricula: chess, from [boardgames-gym](https://github.com/hyruuk/boardgames-gym). The participant plays a whole game against a bot, plays game after game against an opponent that adapts to their level or against one of a set strength, or answers problems, one an episode: a position, and something to answer within a time limit. The rules, the cursor, the pictures, the bots and the course of a trial are all in the package, so a model plays what the participant plays. The level files include one of the shared phases of `common/` and state the game, the task and its timing ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

`uv sync --extra boardgames` (Python 3.11 or later) installs boardgames-gym at the commit `pyproject.toml` pins. It is pure Python, with [python-chess](https://github.com/niklasf/python-chess) for the rules of chess, and it needs no display. It ships its problems: for chess, a bank of 66,740 rated puzzles from [Lichess](https://database.lichess.org/#puzzles) in sixty categories, and seven smaller packs.

The adaptive opponent and the `stockfish` bots play with [Stockfish](https://stockfishchess.org), a program of its own that the package runs and does not bring. Install it on the computer that plays them: `brew install stockfish` on macOS, `sudo apt-get install stockfish` on Ubuntu. The variable `BOARDGAMES_STOCKFISH` names a Stockfish that is somewhere else.

## Keys

The environment's action space is MultiBinary(12): twelve buttons, the same in every game. A phase's `controls` name the buttons its device has.

| Index | Button | What it does |
|---|---|---|
| 0, 1, 2, 3 | up, down, left, right | move the cursor; a held direction repeats |
| 4 | select | pick the piece or the square under the cursor; the second pick plays the move |
| 5 | back | take the last pick back |
| 6, 7 | previous, next | jump through what can be picked now |
| 8, 9, 10, 11 | option 1 to 4 | answer a choice or a yes or no question; choose the piece a pawn becomes |

The shared phases, each for one way to answer:

| Shared phase | Device | Controls |
|---|---|---|
| `play.json` | keyboard | the arrows move the cursor, SPACE selects, BACKSPACE takes back, COMMA and PERIOD jump, 1 to 4 are the options |
| `game.json` | keyboard | the same, and M held 3 s opens the pause menu |
| `match.json` | keyboard | the same as `play.json`: the phase of [game after game](#game-after-game) |
| `play-GMPD3-stick-nav.json` | controller | the stick moves the cursor, A selects, B takes back, LT and RT jump, Y held shows the controls |
| `game-GMPD3-stick-nav.json` | controller | the same, and X held 3 s opens the pause menu |
| `match-GMPD3-stick-nav.json` | controller | the same as `play-GMPD3-stick-nav.json`: the phase of game after game |
| `options.json` | keyboard, or a button box that types digits | 1 to 4 are the options |
| `options-GMPD3-ABXY.json` | controller | A, B, X and Y are the options, and the screen names them so (`option_labels`) |

A controller phase plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

## Options

The levels, in `levels/`. Each chess level also comes for the controller, as `<level>-GMPD3-stick-nav.json` or `<level>-GMPD3-ABXY.json`.

| Level | The participant | Trials | Answers with |
|---|---|---|---|
| `chess_game_random.json`, `chess_game_easy.json`, `chess_game_medium.json` | plays white against a bot, game after game, for 10 min | | the cursor |
| `chess_cursor.json` | brings the cursor to a marked square: the presses of a move, and no chess | 20 of 11.5 s | the cursor |
| `chess_mate_in_1.json` | gives checkmate with one move | 12 of 33 s | the cursor |
| `chess_tactics_easy.json`, `chess_tactics_medium.json`, `chess_tactics_hard.json` | plays the best moves of puzzles rated under 1200, 1200 to 1800, and 1800 or more, for 8 min | as many as fit | the cursor |
| `chess_mate_in_1_choice.json` | says which of four moves is checkmate | 24 of 14 s | one press |
| `chess_mate_in_1_judge.json` | says whether the side to move can give checkmate with one move | 30 of 10 s | one press |

The curricula of the folder itself are long: a run plays `--duration` seconds of one, and the next run goes on from there with `--resume` ([Game after game](#game-after-game)). Each also comes for the controller, as `<curriculum>-GMPD3-stick-nav.json`.

| Curriculum | The participant plays white, game after game, against |
|---|---|
| `chess_adaptive.json` | an opponent that plays as well as the participant does: it rates each of their moves with Stockfish, and needs no level set for them |
| `chess_elo_200.json` to `chess_elo_2400.json`, one every 200 Elo | Stockfish at that strength: the same opponent in every game, in every session and for every participant |

A level of your own includes a shared phase and sets what it changes in `env_kwargs`:

| `env_kwargs` | Values | Default |
|---|---|---|
| `opponent` | in a game, the bot ([Bots](#bots)) | `random` |
| `games` | how many games an episode holds; `null` for game after game until the block ends ([Game after game](#game-after-game)) | 1 |
| `side` | in a game, the participant's side: its name (`white`), its number, or `random` | the side that moves first |
| `problems` | a pack of the game's by its name, a pack file by its path, or the problems themselves as a list. With it the phase plays problems, not games | none |
| `order` | `sequence`, the pack's own order, or `shuffle` | `sequence` |
| `fixation_seconds` | the cross before each trial: a number, or a `[low, high]` range | 0 |
| `preview_seconds` | the position shown before it can be answered | 0 |
| `response_seconds` | the time to answer, each time the participant is asked | none: as long as it takes |
| `feedback_seconds`, `feedback` | how long the result stays, and what it shows: `outcome`, `solution` or `none` | 1, `outcome` |
| `attempt_seconds` | how long a trial lasts after its cross, whenever it is answered: the cross comes back for what is left. It has to hold `reply_seconds` for the opponent's move, `response_seconds` and `feedback_seconds`, or the environment refuses it | none: a trial ends with its feedback |
| `reply_seconds` | the wait before a move that is not the participant's | 0.8 |
| `on_wrong` | after a wrong move: `fail`, or `retry` until the time is over | `fail` |
| `yes_option` | the option that says yes, 1 or 2 | 1 |
| `show_targets`, `show_last_move` | mark what can be picked; mark the move played last | false, true |

Every other key of `env_kwargs` is a rule of the game: `draws` for chess (`automatic` or `strict`).

Two of the environment's options are keys of the phase itself, beside `env_kwargs`. The environment counts every time in ticks, at the phase's `fps`. `option_labels` is what the screen calls the four options, `["1", "2", "3", "4"]` unless the phase says otherwise: a phase for a controller names its buttons there. It is all that a level's game and the game of its controller variant differ in, so both are one task ([Task labels](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/configs-layout.md#task-labels)).

## Trials

A trial is one episode. Its course is the environment's: the cross (`fixation_seconds`), the position with the opponent's last move played on it, the time to answer (`response_seconds`), the result (`feedback_seconds`), and with `attempt_seconds` the cross again until the trial's time is over. With `attempt_seconds`, the trials of a run each take the same time after their cross, whether the answer comes early or late. Each phase sets `show_outcome_duration` to 0, so one trial follows another with no screen between them.

A phase plays the trials of its pack in order from its `seed`: `"seed": 0` starts at the pack's first problem, and episode `n` plays problem `seed + n`. For a second run of the same task that does not repeat the first, set `seed` to the number of trials already played:

```json
{
  "curriculum": [
    {
      "__include": "../common/options.json", "game": "Chess-v0",
      "instructions": {"title": "Chess: which move is checkmate?"},
      "env_kwargs": {"problems": "mate-in-1-choice", "fixation_seconds": [2.0, 6.0], "response_seconds": 12.0, "feedback_seconds": 1.0, "attempt_seconds": 14.0},
      "mode": "episode", "n_episodes": 24, "duration": 495.0, "seed": 24
    }
  ]
}
```

The packs of chess: `core` (the bank), `mate-in-1`, `tactics-easy`, `tactics-medium`, `tactics-hard` (played with the cursor), `mate-in-1-choice`, `mate-in-1-judge` (one press), `cursor` (the control task). `uv run boardgames-problems list` names every pack, and boardgames-gym's [problems page](https://github.com/hyruuk/boardgames-gym/blob/main/docs/problems.md) says what each holds.

For an experiment that compares conditions, `uv run boardgames-problems design` takes the trials of each run from the bank: so many in each cell of a design, the cells alike in what the experiment does not vary, none that the participant has had before. It writes one pack file a run; give its path as `problems`, from the folder the run is started in. boardgames-gym's [trials page](https://github.com/hyruuk/boardgames-gym/blob/main/docs/trials.md) shows how.

## Game after game

`chess_adaptive.json` and the `chess_elo_` curricula are a match each: the participant plays white against one opponent, game after game. They include one shared phase, `match.json`, and differ in the opponent, so a run against one opponent is timed and logged as a run against another. The instructions of `chess_adaptive.json` have one line more, which says that the opponent plays as well as the participant does.

The block is one episode with no end of its own, so a run plays a part of it. Give each run a `--duration`, and start each run with `--resume`. The first run starts at the beginning. A later run goes on with the game and the position where the participant's last run of the same curriculum stopped, in the same session or in a later one.

```bash
uv run nigym play --subject sub-01 --ses 1 --run 1 --rig configs/examples/rigs/laptop.json --duration 600 --resume --curriculum configs/curricula/boardgames/chess_adaptive.json
```

Between two games the result stays for `feedback_seconds`, then a cross for `fixation_seconds`. A game is played to its end: the participant cannot resign. The phase has no pause menu, because its reset would start the episode again: the count of the games, and what an adaptive opponent has learnt.

### The adaptive opponent

`chess_adaptive.json` needs no level for the participant: the opponent finds it from their moves. It follows the dynamic difficulty adaptation of Bontchev and Ivanov, [Dynamic adaptation of difficulty in chess](https://doi.org/10.1109/IS61756.2024.10705231) (2024 IEEE 12th International Conference on Intelligent Systems). At each move, Stockfish scores every legal move of the position; the participant's move is rated against those scores; a rating of the participant is updated; and the opponent plays a move of that rating, with some chance in the choice. The rating starts around 1000 Elo and follows the participant's moves more with each one. What it has learnt of the participant is part of the savestate, so a run with `--resume` goes on with that too.

Two formulas are not the paper's. The rating is the sharpness with which the participant picks good moves, fitted to all their moves, and the opponent draws its own moves with the same sharpness. boardgames-gym's [bots page](https://github.com/hyruuk/boardgames-gym/blob/main/docs/bots.md#an-opponent-that-adapts-to-the-participant) gives both formulas, the reason for them, and what was measured.

To start a participant around another level, name it: `"opponent": "adaptive?start=1600"`. For an opponent that is a little harder to beat than an equal, make it sharper than the participant: `"opponent": "adaptive?sharper=1.1"`.

### An opponent of a set strength

`chess_elo_1200.json` plays the match against Stockfish at 1200 Elo. The opponent does not follow the participant: its strength is the same in every game, in every session and for every participant, so results against it compare between sessions and between participants. Its move follows from the position, the number of the game in the match and the block's seed, which the shared phase pins. So two participants who play the same moves in their first game meet the same replies, on computers with the same Stockfish, and likewise in each later game.

There is a curriculum for each strength from 200 to 2400 Elo, one every 200. For another strength, write a curriculum of your own beside them: it includes the shared phase and names its opponent, a whole number of Elo from 0 to 3000. Name it as they are named, with no hyphen: a file's name up to its first hyphen is the task of its runs ([Task labels](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/configs-layout.md#task-labels)), and `--resume` goes on from the last run of that task. Towards 3000 Elo a move can take longer than `reply_seconds` ([Bots](#bots)).

```json
{
  "curriculum": [
    {
      "__include": "common/match.json", "game": "Chess-v0",
      "instructions": {"title": "Chess"},
      "env_kwargs": {"opponent": "stockfish?elo=1350"}
    }
  ]
}
```

The strength is an engine's rating: Stockfish's own scale from 1320 Elo up, and under it the levels that boardgames-gym measured down from there ([Stockfish, at a strength in Elo](https://github.com/hyruuk/boardgames-gym/blob/main/docs/bots.md#stockfish-at-a-strength-in-elo)). A person rated 1200 at a club can find `chess_elo_1200.json` easier or harder than a player of their own rating. The adaptive opponent's `like_elo` is on the same scale ([What is logged](#what-is-logged)), so it is a place to start from when a participant who has played `chess_adaptive.json` gets an opponent of a set strength. How a participant then scores against that opponent is not measured.

## An example session

`configs/examples/sessions/chess.sh` is a session of chess at the scanner, on the controller: the cursor practice, three runs of 10 min of a match, then a run of problems. `chess-laptop.sh` is the same session on a laptop's keyboard. In the script's head, `OPPONENT=` names the opponent of the match: `adaptive`, or `elo_1200` for Stockfish at 1200 Elo. [Session scripts](https://github.com/hyruuk/neuroimagym/blob/main/docs/sessions/session-scripts.md) says how a script is written and run.

```bash
sh configs/examples/sessions/chess-laptop.sh
```

## Bots

A game's `opponent` is a bot by its name, with options after a `?`. `random` plays any legal move. `greedy` takes what it can with one move. `alphabeta?depth=2` looks two moves ahead, and `mcts?playouts=200` plays games out to weigh its moves. `stockfish?elo=1200` plays with the Stockfish of the computer at a strength in Elo, from 0 to 3000, and `adaptive` at the participant's own ([The adaptive opponent](#the-adaptive-opponent)); boardgames-gym's [bots page](https://github.com/hyruuk/boardgames-gym/blob/main/docs/bots.md) says how each picks its move. Each bot's move follows from the position and the episode's seed, so a game replays from its seed and the participant's button presses. A game that Stockfish has a part in replays with the same build of Stockfish, and the block's `extra` names the build and the hash of its file.

The bot's move is played `reply_seconds` after the participant's. A bot that searches works out its move meanwhile in a process of its own. If its move is not there when it is due, the frames wait for it. In chess, `random`, `greedy`, `alphabeta?depth=2`, `mcts?playouts=200` and Stockfish up to 2400 Elo answer well within the 0.8 s of `reply_seconds`; `alphabeta?depth=3` can take more than a second, and deeper searches much more. These bots play like beginners.

## What is logged

Each frame's variables are the environment's record of the tick: the phase of the trial (`fixation`, `preview`, `response`, `reply`, `feedback`, `rest`, `done`), the position as text (a FEN for chess), who is to move, the cursor and what is picked, the move played on this tick and by whom, the trial's problem and format, the answer given and its time in ticks since the question opened (`rt_ticks`), the outcome with its reason, the bot the game is played against (`opponent`), and how many games of the episode are over (`games`); while a game's result is shown, the outcome and the reason are that game's. `notes` holds what the bot noted of the move it played last, as JSON. The adaptive opponent notes the participant's `sharpness`, the strength of Stockfish that plays as sharply (`like_elo`), how many of the participant's `moves` the rating rests on, and the share of the points that the participant's latest move `gave_away`. So the onset of each phase of each trial is the first frame that names it.

An episode's outcome is `won` for a game won or a problem passed, `lost` for a game lost or a problem failed (a wrong answer, or none in time), and `terminated` for a drawn game. The block's `extra` holds the environment's provenance: the package's version, the game and its rules, every time in ticks, the pack and the hash of its file, the bot. For an episode of several games it also lists the games that are over (`games`): the bot, the outcome, the number of moves and the bot's last notes of each.

The savestate is the environment's own: the position a game or a trial started from, the moves played since, where the trial is in its course, and in an episode of several games the games that are over and what the bot has learnt.
