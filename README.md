# Sliding 15-Puzzle Blitz: Fastest Solver

Exact solver for the 4x4 sliding 15-puzzle. For each board in the input
file it writes the minimum number of single-tile slides needed to reach
the solved board, one answer per line.

Method: bucketed A* search, deepest node first within each f value,
guided by the maximum of four additive pattern-database readings: two
tile partitions, {1,2,5,6,9} / {3,4,7,8,12} / {10,11,13,14,15} and
{1,2,3,4,8} / {5,6,7,10,11} / {9,12,13,14,15}, each read directly and
under transpose mirror. Each table in `tables.txt` was built beforehand
by 0-1 BFS over the abstract space of the blank plus one group's five
tiles, counting only slides of that group's tiles, and stores the
surplus over Manhattan distance with the blank column pooled away.
Every reading is admissible, so the first time the solved board is
opened the answer is proven optimal. Near-solved boards are answered
by a Manhattan-only A* without loading the tables.

[![competition](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-v4/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/hioraeriska/sliding15-blitz-v4/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Bounty: https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012
SPDX-License-Identifier: MIT
