#!/bin/sh
# neuroimagym session: one line per run, in order.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-BC01
RIG=configs/BC/rigs/3T_MIT_GMPD3.json
SES=1
RUN_DURATION=600

# Runs, one per line

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game1-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game4-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 3 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game7-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 4 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game8-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 5 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/rushhour/all-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 6 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/baba_auto/all-GMPD3-ABXY-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 7 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game1-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 8 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game4-GMPD3-stick-nav.json

uv run neuroimagym play --subject $SUBJECT --ses $SES --run 9 --rig "$RIG" --duration $RUN_DURATION --loop --resume --curriculum configs/curricula/aigamestore/game7-GMPD3-stick-nav.json
