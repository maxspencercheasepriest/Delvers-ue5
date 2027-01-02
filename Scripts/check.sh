#!/bin/sh
# Everything that can be proved without Unreal: rules, level reachability, and the level export.
# "Scripts/check.sh shot out.ppm x y z yaw pitch" also renders a view of the greybox.
set -e
cd "$(dirname "$0")/.."; mkdir -p Sim/out; C="${CXX:-c++} -std=c++17 -O2 -pthread"
$C Sim/tests.cpp -o Sim/out/tests && Sim/out/tests
$C Sim/stalk.cpp -o Sim/out/stalk && Sim/out/stalk
for t in cpp parasite steer melee crowd stir stride weight yourself pair lamps blight far lighting ease relief sheen weather shots impacts aim water loop hud perks bosses bounty train limp play gallery ground arrivals sounds carry factions finds update net flock mates server; do python3 Scripts/test_$t.py; done
$C Sim/export.cpp -o Sim/out/export && Sim/out/export > Content/Python/cathedral.tsv && echo "exported $(wc -l < Content/Python/cathedral.tsv) lines"
if [ "$1" = shot ]; then shift; $C -O3 -ffast-math Sim/preview.cpp -o Sim/out/preview; Sim/out/preview "$@"; fi
