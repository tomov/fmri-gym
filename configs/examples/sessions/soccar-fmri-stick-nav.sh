#!/bin/sh
# neuroimagym session: one line per run, in order.
# Soccar: the practice, 1v1 matches at three difficulties, the drills, then the matches again.

set -e  # Exit on error

# Session parameters
SUBJECT=sub-01
RIG=configs/examples/rigs/fmri.json
SES=1

# The session's recording (nigym record): started first, stopped when the script ends.
RECORDING=$(uv run nigym record start --subject "$SUBJECT" --ses "$SES" --rig "$RIG" --session-pid $$)
trap 'uv run nigym record stop "$RECORDING"' EXIT
trap 'exit 130' INT TERM HUP

# Runs, one per line

uv run nigym play --subject $SUBJECT --ses $SES --run 1 --rig "$RIG" --curriculum configs/curricula/soccar/levels/practice-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 2 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_beginner-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 3 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_easy-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 4 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_medium-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 5 --rig "$RIG" --curriculum configs/curricula/soccar/levels/drills-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 6 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_beginner-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 7 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_easy-GMPD3-stick-nav.json

uv run nigym play --subject $SUBJECT --ses $SES --run 8 --rig "$RIG" --curriculum configs/curricula/soccar/levels/1v1_medium-GMPD3-stick-nav.json
