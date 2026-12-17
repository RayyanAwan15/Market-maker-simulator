# Market making Simulator

A Python simulation of a market maker quoting bid and ask prices for a single stock. It models adverse selection, inventory risk and price discovery, and uses Monte Carlo experiments to find which settings give the best risk-adjusted profit (Sharpe ratio).
Built from scratch while learning Python, as a first-year Electrical & Electronic Engineering student at the University of Sheffield.

## How it works

Each simulation runs for 1,000 steps. In every step:

1. **The price secretly moves** up or down by `vol` (a random walk).
2. **The market maker quotes** a bid (buy price) and ask (sell price) around its view of the price, separated by `spread`.
3. **Inventory skew:** quotes are shifted by `-k × inventory`, so holding too many shares lowers prices and pushes inventory back towards zero.
4. **Random customers** (noise traders) buy or sell, less often the further the quotes are from fair value.
5. **Informed traders** get a tip about the next move (correct with probability `accuracy`) and trade only when they profit, which causes adverse selection.
6. **Profit is marked to market:** cash + inventory × current price.

There are two versions of the market maker:
- **`runsim` (perfect information):** knows the true price. Used as a benchmark.
- **`runsimlearning` (realistic):** does not know the true price. It quotes around its own estimate and nudges it up after each buy and down after each sell, learning the price from order flow.

## Results

### 1. Inventory skew vs spread
![Sharpe ratio by spread and skew strength](heatmap_k_spread.png)

- No skew (k = 0) is the worst row: inventory drifts and profit swings widely.
- Sharpe peaks around **k ≈ 0.5 with spreads of 2–3**.
- Very large k over-corrects, selling below fair value.

### 2. Volatility vs spread
![Sharpe ratio by spread and volatility](heatmap_vol_spread.png)

- **The best spread widens as volatility rises:** spread 2 at vol 0.5–1, spread 4 at vol 2.
- Reason: an informed trader's edge is roughly `vol − spread/2`. Spread 4 is the first spread that shuts them out at vol 2.
- Volatility mainly increases risk (standard deviation) rather than reducing average profit.

### 3. Best vs worst settings
![Profit distribution for best and worst settings](profit_histogram.png)

- **Best** (spread 2, vol 0.5): mean profit ≈ £680, tightly clustered, no losing runs.
- **Worst** (spread 1, vol 2): mean ≈ £217, much wider spread of results, some losing runs.
- The two distributions don't overlap at all.

### 4. Learning the price (price discovery)
| Market maker | Sharpe ratio |
| Perfect information (benchmark) | ≈ 13 |
| Learning, best nudge size (1) | ≈ 2 |
| Learning, nudge 0 (never updates) | negative, loses money |

- Too small a nudge lags behind the real price, and too large a nudge overreacts to random trades.
- **Moving from perfect to incomplete information cut the Sharpe ratio from about 13 to about 2.** Working out the true price is the hard part of market making.

## Limitations

- Prices move by a fixed ±vol each step (no jumps or trends).
- Customer behaviour follows a simple fixed formula.
- One market maker, with no competitors, fees or latency.
- No limit on how many shares can be held or owed.
- Results come from simulation, not real market data.

## Next steps

- Add a competing market maker.
- Add hard inventory limits.
- Implement the Avellaneda–Stoikov optimal market-making model.
- Test on real price data (backtesting).
- Plot price, estimate, inventory and profit over a single run.

## Author

Rayyan Awan, Electrical & Electronic Engineering, University of Sheffield
