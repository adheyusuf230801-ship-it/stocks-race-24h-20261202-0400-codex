"""Cross-sectional trend rotation bot for the make.fun bars replay."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars


LOOKBACK = 60
REBALANCE = 70
SLOTS = 3
ENTRY_THRESHOLD_NUM = 1       # 0.10 percent over LOOKBACK
ENTRY_THRESHOLD_DEN = 1000
ORDER_SIZE_USDC = 250_000_000  # 250 USDC in quote micro-units
MAX_SLIPPAGE_BPS = 10_000


class Strategy:
    def __init__(self):
        self.history = {}
        self.next_rebalance = LOOKBACK
        self.waiting_for_buys = []

    def remember(self, state, batch):
        for bar in batch["bars"]:
            symbol = bar["symbol"]
            close = int(bar["c"])
            values = self.history.setdefault(symbol, [])
            values.append(close)
            # Keeping a bounded history makes the per-bar work constant.
            if len(values) > LOOKBACK + 2:
                del values[:-LOOKBACK - 2]

    def ranked_target(self, state):
        ranked = []
        for symbol in state.symbols:
            values = self.history.get(symbol, [])
            if len(values) <= LOOKBACK:
                continue
            now = values[-1]
            then = values[-1 - LOOKBACK]
            # Cross-multiply instead of using floats. The hurdle filters out
            # flat-window noise and leaves room for the round-trip cost.
            long_move = now * ENTRY_THRESHOLD_DEN > then * (ENTRY_THRESHOLD_DEN + ENTRY_THRESHOLD_NUM)
            if long_move:
                ranked.append((now * 1_000_000 // then, symbol))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return [symbol for _, symbol in ranked[:SLOTS]]

    def buy_orders(self, state, target):
        orders = []
        held = set(state.positions)
        for symbol in target:
            if symbol in held or len(orders) >= SLOTS:
                continue
            if state.close(symbol) is None:
                continue
            room = state.weight_room(symbol)
            amount = min(ORDER_SIZE_USDC, state.cash, room)
            if amount < int(state.hello["fees"]["min_notional_quote_units"]):
                continue
            orders.append({
                "side": "buy",
                "symbol": symbol,
                "notional_quote_units": amount,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            })
        return orders

    def on_batch(self, state, batch):
        self.remember(state, batch)
        # A sell and a buy in the same reply cannot use the sell proceeds.
        # Defer replacement buys by one bar so rotation remains fully funded.
        if self.waiting_for_buys:
            target = self.waiting_for_buys
            self.waiting_for_buys = []
            return self.buy_orders(state, target)
        if state.seq < self.next_rebalance:
            return []
        self.next_rebalance += REBALANCE
        target = self.ranked_target(state)
        wanted = set(target)
        sells = []
        for symbol, holding in state.positions.items():
            if symbol not in wanted:
                sells.append({
                    "side": "sell",
                    "symbol": symbol,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
        if sells:
            self.waiting_for_buys = target
            return sells
        return self.buy_orders(state, target)


strategy = Strategy()
makefun_bars.run(strategy.on_batch)
