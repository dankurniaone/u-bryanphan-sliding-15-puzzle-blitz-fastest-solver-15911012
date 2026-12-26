# Sliding 15-Puzzle Blitz

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/dankurniaone/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/dankurniaone/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact solver for a file of 4x4 sliding 15-puzzles. Each board gets one line back: the fewest single-tile slides that solve it.

The bound comes from five ways of splitting the fifteen tiles into three groups of five. For each group a table in `tables.txt` says how many moves of that group's own tiles are needed to bring them home, beyond their Manhattan distance. A partition's bound is the board's Manhattan distance plus its three table values, and the search uses the largest of the five. That bound never overshoots, because each move slides a tile from exactly one group in a partition.

Search is iterative deepening on that bound. Each round keeps a transposition table, so a board reached again at no fewer moves is not opened twice. A board's answer is the first bound that reaches the solved board, after every smaller bound has been searched in full.

Run it with `python3 -P -s main.py`. It reads the single `.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`) and writes the matching `.out` file in `/output` (or `$MAKEFUN_OUTPUT_DIR`).
