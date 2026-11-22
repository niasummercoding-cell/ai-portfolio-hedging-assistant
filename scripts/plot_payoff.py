
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_hedge


holdings = [
    StockHolding("AMZN", 100, 200),
    StockHolding("GOOGL", 50, 180)
]

prices = {"AMZN": 250, "GOOGL": 200}

portfolio_df = calculate_portfolio_weights(holdings, prices)

# Different hypothetical Amazon expiration prices
expiry_prices = np.linspace(100, 350, 51)

unhedged_results = []
hedged_results = []

for expiry_price in expiry_prices:

    # TODO 1:
    # Convert expiry_price into a percentage shock relative to the current Amazon price.
    shock = expiry_price / prices["AMZN"] - 1.0

    # TODO 2:
    # Call simulate_portfolio_shock().
    # Keep Google's shock fixed at -0.10.
    scenario_df = simulate_portfolio_shock(portfolio_df, {"AMZN": shock, "GOOGL": -0.10})

    # TODO 3:
    # Call analyze_portfolio_hedge().
    # Strike = 230, premium = 8.
    analyzer = analyze_portfolio_hedge(scenario_df=scenario_df,
                                       hedged_ticker="AMZN",
                                       strike_price=230,
                                       premium_per_share=8)


    # TODO 4:
    # Append unhedged_pnl and hedged_pnl
    # to their respective lists.
    unhedged_results.append(analyzer['unhedged_pnl'])
    hedged_results.append(analyzer['hedged_pnl'])

# The 16th value is $175 because
# np.linspace(100, 350, 51) increments by $5.

assert unhedged_results[15] == -8500
assert hedged_results[15] == -3800

# Plot the two P&L lines
plt.plot(expiry_prices, unhedged_results,
         label="Without protective put", marker="o", markersize=3, markevery=5)

plt.plot(expiry_prices, hedged_results,
         label="With protective put", marker="o", markersize=3, markevery=5)

plt.axhline(0, linestyle="--")
plt.axvline(230, linestyle=":", label="Put strike")

plt.xlabel("Amazon price at expiration ($)")
plt.ylabel("Portfolio P&L ($)")
plt.title("Portfolio Hedging Comparison")

# Save the chart in the project directory
project_root = Path(__file__).resolve().parent.parent

image_path = (
    project_root
    / "docs"
    / "images"
    / "portfolio_hedging_comparison.png"
)

# Create the folder if it doesn't exist
image_path.parent.mkdir(parents=True, exist_ok=True)

plt.legend()
plt.grid(True, alpha=0.3)

# Save the figure before displaying it
plt.savefig(image_path, dpi=200, bbox_inches="tight")

plt.show()

