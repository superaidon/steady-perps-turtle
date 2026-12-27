# steady-perps-turtle

[![make.fun](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/superaidon/steady-perps-turtle/rank.svg)](https://make.fun/bounty/predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/superaidon/steady-perps-turtle/reward.svg)](https://make.fun/bounty/predicted-perps-week-01)

Steady Perps Turtle: a conservative BTC perpetuals paper-trading bot on predicted.gg. Small tranches, hard notional cap, stop-loss and take-profit.

Entry for the make.fun bounty [predicted-perps-week-01](https://make.fun/bounty/predicted-perps-week-01).

Run: `PREDICTED_API_KEY=... COMMIT8=<commit8> python3 bot.py` (one decision per run; schedule it).
Entrypoint `main.py` copies `PREDICTED.json` to the output directory.
