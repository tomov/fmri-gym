# Board games curricula

The `boardgames` backend's curricula: chess, and the games of k in a row, from [boardgames-gym](https://github.com/hyruuk/boardgames-gym). The participant plays a whole game against a bot, or answers problems, one an episode: a position, and something to answer within a time limit. The rules, the cursor, the pictures, the bots and the course of a trial are all in the package, so a model plays what the participant plays. The level files include one of the shared phases of `common/` and state the game, the task and its timing ([Shared phases](https://github.com/hyruuk/neuroimagym/blob/main/docs/reference/curriculum.md#shared-phases-__include)).

## Installation

`uv sync --extra boardgames` (Python 3.11 or later) installs boardgames-gym at the commit `pyproject.toml` pins. It is pure Python, with [python-chess](https://github.com/niklasf/python-chess) for the rules of chess, and it needs no display. It ships its problems: for chess, a bank of 26,027 rated puzzles from [Lichess](https://database.lichess.org/#puzzles) and seven smaller packs.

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
| `play-GMPD3-stick-nav.json` | controller | the stick moves the cursor, A selects, B takes back, LT and RT jump, Y held shows the controls |
| `game-GMPD3-stick-nav.json` | controller | the same, and X held 3 s opens the pause menu |
| `options.json` | keyboard, or a button box that types digits | 1 to 4 are the options |
| `options-GMPD3-ABXY.json` | controller | A, B, X and Y are the options, and the screen names them so (`option_labels`) |

A controller phase plays on a rig whose `"inputs"` list the GMPD3 or an Xbox controller.

## Options

The levels, in `levels/`. Each chess level also comes for the controller, as `<level>-GMPD3-stick-nav.json` or `<level>-GMPD3-ABXY.json`.

| Level | The participant | Trials | Answers with |
|---|---|---|---|
| `chess-game-random.json`, `chess-game-easy.json`, `chess-game-medium.json` | plays white against a bot, game after game, for 10 min | | the cursor |
| `chess-cursor.json` | brings the cursor to a marked square: the presses of a move, and no chess | 20 of 11.5 s | the cursor |
| `chess-mate-in-1.json` | gives checkmate with one move | 12 of 33 s | the cursor |
| `chess-tactics-easy.json`, `chess-tactics-medium.json`, `chess-tactics-hard.json` | plays the best moves of puzzles rated under 1200, 1200 to 1800, and 1800 or more, for 8 min | as many as fit | the cursor |
| `chess-mate-in-1-choice.json` | says which of four moves is checkmate | 24 of 14 s | one press |
| `chess-mate-in-1-judge.json` | says whether the side to move can give checkmate with one move | 30 of 10 s | one press |
| `connectfour-game.json` | plays Connect Four against a bot for 5 min | | the cursor |
| `tictactoe-problems.json` | answers problems of tic-tac-toe | 12 of 11.5 s | the cursor, or one press |

A level of your own includes a shared phase and sets what it changes in `env_kwargs`:

| `env_kwargs` | Values | Default |
|---|---|---|
| `opponent` | in a game, the bot ([Bots](#bots)) | `random` |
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
| `option_labels` | what the four options are called on the device | `["1", "2", "3", "4"]` |
| `show_targets`, `show_last_move` | mark what can be picked; mark the move played last | false, true |

Every other key of `env_kwargs` is a rule of the game: `draws` for chess (`automatic` or `strict`); `rows`, `cols`, `k` and `gravity` for k in a row. The environment counts every time in ticks, at the phase's `fps`, so `fps` is not a key of `env_kwargs`.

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

## Bots

A game's `opponent` is a bot by its name, with options after a `?`. `random` plays any legal move. `greedy` takes what it can with one move. `alphabeta?depth=2` looks two moves ahead, and `mcts?playouts=200` plays games out to weigh its moves. Each bot's move follows from the position and the episode's seed, so a game replays from its seed and the participant's button presses.

The bot's move is played `reply_seconds` after the participant's. A bot that searches works out its move meanwhile in a process of its own. If its move is not there when it is due, the frames wait for it. In chess, `random`, `greedy`, `alphabeta?depth=2` and `mcts?playouts=200` answer well within the 0.8 s of `reply_seconds`; `alphabeta?depth=3` can take more than a second, and deeper searches much more. These bots play like beginners.

## What is logged

Each frame's variables are the environment's record of the tick: the phase of the trial (`fixation`, `preview`, `response`, `reply`, `feedback`, `rest`, `done`), the position as text (a FEN for chess), who is to move, the cursor and what is picked, the move played on this tick and by whom, the trial's problem and format, the answer given and its time in ticks since the question opened (`rt_ticks`), and the outcome with its reason. So the onset of each phase of each trial is the first frame that names it.

An episode's outcome is `won` for a game won or a problem passed, `lost` for a game lost or a problem failed (a wrong answer, or none in time), and `terminated` for a drawn game. The block's `extra` holds the environment's provenance: the package's version, the game and its rules, every time in ticks, the pack and the hash of its file, the bot.

The savestate is the environment's own: the position a game or a trial started from, the moves played since, and where the trial is in its course.
