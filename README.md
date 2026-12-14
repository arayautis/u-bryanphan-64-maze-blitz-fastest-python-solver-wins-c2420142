# 64-Maze Blitz: Fastest Python Solver Wins

[![64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/arayautis/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/arayautis/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

**Bit-parallel bidirectional BFS with average-degree routing to a flat
corridor BFS — 7.2 ms vs 113.2 ms for a plain deque BFS (15.7x) on the
practice test, 110.9 ms vs 1262.0 ms (11.4x) over a 13-suite synthetic
replica of the hidden tests.**

## How it works

The program reads the only file in `/input` (or `$MAKEFUN_INPUT_DIR`) and
writes the answers to the matching `.out` file in `/output` (or
`$MAKEFUN_OUTPUT_DIR`); stdin/stdout are not used.

Each maze's raw bytes are turned into an open-cell bitmask in C:
`bytes.translate` maps `.`/`S`/`E` to `1` and `#`/newline to `0`, then
`int(..., 2)` parses the binary string. The newline becomes a padding
wall bit at the end of every row, so the flat mask has width `C+1` and a
step right off the last column lands on a padding bit that is never open
— no edge masks needed.

Vertex and edge counts of the open-cell graph come from popcounts of
shifted masks (`open & (open >> 1)`, `open & (open >> (C+1))`), and the
average degree routes each maze to the search that fits its shape:

- **Average degree >= 2.3** (open grids, rooms, caves, random walls):
  frontiers are wide, so **bit-parallel bidirectional BFS** expands a
  whole frontier with a few big-int shifts/ORs per level:
  `((f >> 1) | (f << 1) | (f >> w) | (f << w)) & unvisited`.
  Each side keeps its unvisited set; a new frontier meeting the other
  side's visited set is exactly the part of it missing from the other's
  unvisited set (`fa & ub != fa`), which saves maintaining visited masks.
  Sides expand alternately one level at a time, so when a frontier first
  meets the other ball the answer is `da + db`: any shorter path would
  have a cell in both balls (or an edge between them) that an earlier
  expansion would already have reported, and the meeting cell's distance
  from the far end cannot be below `db` without the same contradiction.
  A side whose frontier dies proves `-1` — this makes the
  pocket-unreachable mazes (E walled into a small pocket, the rest open)
  finish in a handful of levels instead of searching the whole grid.
- **Average degree < 2.3** (perfect/braided/serpentine/spiral corridors):
  frontiers stay a cell or two wide while distances run into the
  thousands, so a bit frontier would pay a full-width big-int operation
  per step. These use a **flat padded-grid BFS**: the grid is a list of
  ints (newline bytes are walls, one wall row above and below), the queue
  is a list with a head index, and neighbours are `p-1, p+1, p-w, p+w`
  with no bounds checks.

The 2.3 threshold was picked from measurements: bit-parallel wins from
average degree ~2.45 up (dense random walls) and loses below ~2.2
(braided corridors), with a wide margin on both sides.

## Benchmarks

Local machine, Python 3.12, best of 5 runs, solve time only (no process
start). Baselines: a plain `collections.deque` BFS over `(row, col)`
pairs with a distance dict, and a flat padded-grid BFS like the
reference program described in the rules. Synthetic suites mirror the
hidden tests' kinds and sizes (each at most ~250k cells); all three
solvers agree on every answer.

| suite | cells | deque BFS | flat BFS | this entry |
|---|---:|---:|---:|---:|
| practice (public, 40 mazes) | 212,393 | 113.2 ms | 29.7 ms | **7.2 ms** |
| small 64 | 28,715 | 18.6 ms | 5.3 ms | **1.2 ms** |
| random walls 64 | 129,106 | 69.3 ms | 19.9 ms | **3.0 ms** |
| mixed 64 | 81,971 | 58.0 ms | 15.3 ms | **2.7 ms** |
| dense random 37 | 148,794 | 7.7 ms | 2.5 ms | **1.1 ms** |
| mixed 31 | 59,438 | 41.6 ms | 10.7 ms | **2.0 ms** |
| rooms 29 | 185,600 | 121.5 ms | 30.8 ms | **4.0 ms** |
| open 19 | 190,000 | 233.2 ms | 56.4 ms | **11.1 ms** |
| pocket-unreachable 26 | 260,000 | 325.5 ms | 76.5 ms | **1.2 ms** |
| caves 19 | 153,900 | 68.1 ms | 17.1 ms | **4.7 ms** |
| serpentine 39 | 252,720 | 128.5 ms | 50.6 ms | **47.1 ms** |
| perfect 31 | 256,711 | 68.5 ms | 24.0 ms | **23.2 ms** |
| braided 120x120 x1 | 14,161 | 8.4 ms | 2.6 ms | **2.4 ms** |
| **total** | | **1262.0 ms** | **341.4 ms** | **110.9 ms** |

That is 11.4x faster than the plain deque BFS and 3.1x faster than the
flat-grid BFS overall, and faster on every suite — including the
corridor suites, where the routing keeps it on the flat BFS (slightly
ahead there thanks to the list-of-ints grid).

## Correctness

- All 3 public examples (brief, edges, practice) match the reference
  outputs exactly, run end-to-end through the file interface.
- 3,000 random mazes (2-30 rows/cols, wall probability 0-0.7) plus edge
  shapes (2x2, 2x120, 120x2, S adjacent to E, S boxed in, diagonal-only
  E) agree with an independent deque-BFS reference.
