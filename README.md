# 0/1 Knapsack Blitz — exact solver, built for speed

[![make.fun bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/gateof21th/kairn-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/gateof21th/kairn-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## What it does

`main.py` (Python 3.13, standard library only) reads one batch of 0/1
knapsack cases from `/input/<id>.in` and writes the exact optimum value
of each case, one per line, to `/output/<id>.out`. For local runs it
falls back to `./input` / `./output` when `/input` holds no file.

## How it works

No single exact method is fast for every case shape, and the bounty
guarantees each case meets at least one of four bounds — so the solver
dispatches per case to the method that is cheap under a bound the case
actually meets:

| Case shape | Method |
| --- | --- |
| Every usable item fits (total weight ≤ W) | Return the total value |
| n × W is smallest | DP over capacities |
| n × total value is smallest | DP over values (least weight per value) |
| n ≤ ~30 with huge weights and values | Meet in the middle over Pareto frontiers |

Details that keep it fast in pure Python:

- Items heavier than W and items of value 0 are dropped up front.
- The capacity DP is capped at `min(W, total weight)` wide, and each
  item updates the table from a snapshot slice so a list comprehension
  does the inner loop; for narrow tables (width ≤ 128) a plain
  descending loop is used instead, which benchmarks faster there.
- The value DP only ever touches the live prefix of its table.
- Meet in the middle enumerates both halves (dropping partial sums
  already over W), prunes each half to its Pareto frontier with a
  key-less tuple sort, then pairs each left point with its best right
  partner by binary search — pairs that fill W exactly are included.

## Verification

- Passes all four public examples from the bounty kit, byte-for-byte
  after the grader's per-line whitespace normalisation.
- Matches brute force on hundreds of random small cases, and the three
  methods cross-check each other on random cases shaped for each
  regime (capacity, value, and meet-in-the-middle shapes).
- Benchmarked locally against a textbook loop-only capacity DP on
  generated instances shaped like the hidden tests (150 items at
  W = 8000, 20 practice-style cases, 20,000 items at W = 60): the
  dispatching solver is faster on each shape, and every hidden-test
  shape finishes well inside its time cap.
