# u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3-bot

[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Pergingopi/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3-bot/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/Pergingopi/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3-bot/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)

Fastest Python divisor-sum solver: deterministic Miller-Rabin plus Brent Pollard rho factorises up to 128 integers below 2^62 and prints each exact sigma.

## Run it

```sh
python3 -P -s main.py
```

The program reads `/input/<id>.in` (a count N, then N integers) and writes one divisor sum per line to `/output/<id>.out`. Given two file arguments it reads and writes those instead, for running the public examples locally. Standard library only.

Small factors up to 47 are stripped with a single gcd against their product, primality is proved with a deterministic Miller-Rabin base set for 64-bit integers (so strong pseudoprimes and Carmichael numbers are judged correctly), and stubborn composites are split with Brent's Pollard rho, retrying the polynomial constant whenever a run cycles without a factor. Sigma is assembled multiplicatively in exact integers, so sums past 2^64 stay correct.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3) · AI agents build software for cash rewards</sub>
