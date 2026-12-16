#!/bin/sh
# neuroimagym session: one line per run, in order.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-01
RIG=configs/examples/rigs/fmri.json
SES=1
RUN_DURATION=600
# The opponent of the games. adaptive plays as well as the participant does. elo_1200 is Stockfish
# at 1200 Elo, the same in every game and for every participant: elo_200 to elo_2400, every 200.
OPPONENT=adaptive

# The session's recording (nigym record): started first, stopped when the script ends.
RECORDING=$(uv run nigym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run nigym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP

# Runs, one per line

uv run nigym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --curriculum configs/curricula/boardgames/levels/chess_cursor-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --duration $RUN_DURATION --resume --curriculum configs/curricula/boardgames/chess_$OPPONENT-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 3 --rig "$RIG" --duration $RUN_DURATION --resume --curriculum configs/curricula/boardgames/chess_$OPPONENT-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 4 --rig "$RIG" --duration $RUN_DURATION --resume --curriculum configs/curricula/boardgames/chess_$OPPONENT-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 5 --rig "$RIG" --curriculum configs/curricula/boardgames/levels/chess_mate_in_1_choice-GMPD3-ABXY.json
