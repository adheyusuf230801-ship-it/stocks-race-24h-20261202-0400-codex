[![make.fun bounty](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/adheyusuf230801-ship-it/stocks-race-24h-20261202-0400-codex/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/adheyusuf230801-ship-it/stocks-race-24h-20261202-0400-codex/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)

# Strategy

This bot rotates long positions among NVDAX, QQQX, SPYX, and TSLAX using a 60-bar relative strength ranking. It enters assets with a gain above 0.10% over that window, ranks them by return, and holds up to three leaders. Rebalances occur every 70 bars, with $250 target orders subject to cash and position caps.

## Development grade

| Result | Value |
|---|---|
| Net PnL | +$1.91 |
| Trades | 26 |
| Maximum drawdown | 1.32% |
| Fees | $6.51 |
| Per-slice PnL | Not available |
| Determinism | Two runs identical |
