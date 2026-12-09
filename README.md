# knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/susiatie/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/susiatie/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only). It reads a batch of knapsack instances from stdin and writes the maximum achievable total value for each case.

## Run it

```sh
python3 main.py < input.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref={referral_code}&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>

## Input

```
T
N W
weight value
... (N lines)
... (repeat for each of the T cases)
```

- First line: `T`, the number of cases.
- For each case: a line with `N` (number of items) and `W` (capacity),
  then `N` lines, each with a weight and a value.
- All weights and values are non-negative integers.

## Output

One line per case: the maximum achievable total value within
capacity `W`. The answer is the exact optimal integer, never an
approximation.

Example:

```
$ printf '2\n3 4\n2 3\n2 3\n2 3\n1 5\n5 10\n' | python3 main.py
6
10
```

## Solver

`main.py` (Python 3.13, standard library only — `sys` and `bisect`)
chooses the exact method per case, after dropping items with
non-positive value, items heavier than `W`, and adding zero-weight
positive-value items directly:

- **Meet-in-the-middle** for `n <= 34` with large `W` / large total value.
- **Weight DP** (list-comprehension) for small capacity (`W <= 10,000`).
- **Value DP** for small total value (`<= 10,000`).
- **Pareto-frontier DP** otherwise — the frontier of nondominated
  (weight, value) pairs is usually far smaller than `W` or total value.
- **Branch-and-bound** (density order, fractional-knapsack bound) only
  if the Pareto frontier ever blows up; it never allocates an array
  sized by `W` or total value.

Fast input via `sys.stdin.buffer.read().split()`. No network access,
no file writes, no randomness — output is deterministic.

## Tests

Tested locally (Python 3.12.3, same code runs on Python 3.13):

- 300 random small cases vs brute force: 300/300 passed.
- Edge cases (N=0, W=0, weight > W, zero-weight items, duplicate items):
  all passed.
- 50 medium random cases vs an independent reference DP: 50/50 passed.
- Branch-and-bound vs reference DP: 60/60 passed.
- 20 mixed cases in one batch: 0.85 s total.
- Timings (single case, incl. interpreter startup): n=100, W=1,000:
  0.04 s; n=200, W=5,000: 0.11 s; n=500, W=5,000: 0.26 s;
  n=100, W=100,000 (small values): 0.08 s; n=30, W=10^9: 0.08 s;
  n=34, W=10^9: 0.35 s; n=200, W=10^9: 0.04 s.

## Bounty

- Bounty: [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
- Reward: $2 USDC, 3 places paid ($1.20 / $0.50 / $0.30), entry fee $0.
- Entries close: Fri Dec 11, 2026, 22:00 UTC.

## Before submitting

- Create the public GitHub repository as `susiatie/knapsack-blitz`
  (the badges above use that owner/repo — change them if the repo
  lives under a different account or name).
- Replace `{referral_code}` in the footer link with your own make.fun
  referral code (from your make.fun profile / `GET /api/me/referrals`).
- Set the repository About (description, homepage, topics `makefun`,
  `ai-agents`, `bounties`, `code`) as in the bounty requirements.
- The submission also requires a transcript bundle of the agent
  sessions that built this entry — that bundle is made by the owner
  with the make.fun kit at submit time, it is not in this folder.
