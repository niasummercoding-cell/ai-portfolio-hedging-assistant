
import numpy as np
import matplotlib.pyplot as plt

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_hedge
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge


def plot_portfolio_payoff(portfolio_df,
                          expiry_prices,
                          strike_price,
                          premium_per_share,
                          hedged_ticker,
                          current_prices,
                          other_shocks,
                          selected_expiry_price: float | None = None,
                          selected_result: dict | None = None,
                          put_contracts: int | None = None
                          ):
    unhedged_results = []
    hedged_results = []

    # Create the put once, outside the scenario loop
    put = None

    if put_contracts is not None:
        put = PutContract(
            strike_price=strike_price,
            premium_per_share=premium_per_share,
            contracts=put_contracts
        )

    for expiry_price in expiry_prices:
        # TODO 1: Calculate the stock price shock
        shock = expiry_price / current_prices[hedged_ticker] - 1.0

        # TODO 2: Combine other stock shocks with the hedged stock shock
        shocks = {
            **other_shocks,
            hedged_ticker: shock
        }

        # TODO 3: Simulate the portfolio scenario
        scenario_df = simulate_portfolio_shock(
            portfolio_df=portfolio_df,
            shocks=shocks
        )

        # TODO 4: Analyze the protective put

        if put is None:
            # Legacy full-share coverage calculation
            result = analyze_portfolio_hedge(
                scenario_df=scenario_df,
                hedged_ticker=hedged_ticker,
                strike_price=strike_price,
                premium_per_share=premium_per_share
            )
        else:
            # New contract-based calculation
            result = analyze_portfolio_contract_hedge(
                scenario_df=scenario_df,
                hedged_ticker=hedged_ticker,
                put=put
            )

        # TODO 5: Save the results for plotting
        unhedged_results.append(result["unhedged_pnl"])
        hedged_results.append(result["hedged_pnl"])



    # Create a Matplotlib figure and axes
    fig, ax = plt.subplots(figsize=(10, 5))

    # Plot portfolio P&L
    ax.plot(
        expiry_prices,
        unhedged_results,
        label="Without protective put",
        marker="o",
        markersize=3,
        markevery=5
    )

    ax.plot(
        expiry_prices,
        hedged_results,
        label="With protective put",
        marker="o",
        markersize=3,
        markevery=5
    )


    # Highlight the selected scenario
    if selected_expiry_price is not None and selected_result is not None:

        ax.axvline(
            selected_expiry_price,
            color="gray",
            linestyle="--",
            alpha=0.7,
            label="Selected scenario"
        )

        ax.scatter(
            selected_expiry_price,
            selected_result["unhedged_pnl"],
            color="tab:blue",
            s=90,
            zorder=5
        )

        ax.scatter(
            selected_expiry_price,
            selected_result["hedged_pnl"],
            color="tab:orange",
            s=90,
            zorder=5
        )


    # Reference lines
    ax.axhline(0, linestyle="--")
    ax.axvline(
        strike_price,
        linestyle=":",
        label="Put strike"
    )

    # Chart labels
    ax.set_xlabel(f"{hedged_ticker} price at expiration ($)")
    ax.set_ylabel("Portfolio P&L ($)")
    ax.set_title("Portfolio Hedging Comparison")

    ax.legend()
    ax.grid(True, alpha=0.3)

    return fig






