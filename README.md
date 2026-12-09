# Bidirectional Bit-Parallel BFS

Entry for the make.fun bounty [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

[![Bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/yovmiar19/64-maze-blitz-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/yovmiar19/64-maze-blitz-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

## Approach

Per-row bigint bit-parallel layered BFS, run bidirectionally (from `S` forward and from `E` backward, expanding the smaller frontier first, stopping at the first frontier-frontier meeting). Each grid row is one Python int used as a bitmask, so one operation processes a whole row in C. Destructive visited marking clears bits out of the per-row open masks — no separate visited array, no queue, no distance array; distance is the layer counter.

Parsing is all C-speed: one bytes read, `split()` tokens, rows translated to bitmasks in one shot. File I/O only: reads `/input/<id>.in`, writes `/output/<id>.out` (stdin is closed and stdout is never read in grading).

Verified locally: 17/17 cases pass (3 kit examples + 14 generated batches mirroring every hidden-test shape), 5/5 reps, byte-identical deterministic output, ~14% faster overall than the house flat-BFS reference (net ~22% after the null-entry startup).
