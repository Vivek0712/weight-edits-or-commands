#!/bin/bash
# ./build.sh    numbers, figures and PDF, from edit/results-spanning/ and edit/results/; stops if anything is missing
# data/strip.json is written by figures/record.py, which needs the simulator (see there)
# python -P: figures/numbers.py must not hide the standard module of the same name
set -e; cd "$(dirname "$0")/figures"; export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/common"
run() { nice uv run --no-project --python 3.12 --with numpy==2.5.5 --with matplotlib --with mujoco==4.2.0 python -P "$@"; }
for f in numbers fig_runs fig_search fig_strip fig_method fig_first fig_range; do run $f.py; done
cd ..; cp ../RULE.md rule.txt; cp ../experiments/PROMPT-llm.md prompt.txt; [ -f main.tex ] && tectonic --keep-intermediates main.tex && rm -f main.aux main.out main.log main.blg
