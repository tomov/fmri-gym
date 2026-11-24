#!/bin/sh
# neuroimagym session: one line per run, in order.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-01
RIG=configs/examples/rigs/xbox.json
SES=1
RUN_DURATION=600

# The session's recording (neuroimagym record): started first, stopped when the script ends.
RECORDING=$(uv run neuroimagym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run neuroimagym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP

# Runs, one per line

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game1-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game4-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 3 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game7-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 4 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game8-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 5 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/rushhour/all-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 6 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/baba_auto/all-GMPD3-stick-nav.json
