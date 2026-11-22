
import pytest

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import compare_protective_put
from hedging.hedge_analysis import analyze_portfolio_hedge


def test_amazon_hedge_portfolio():

    holdings = [
        StockHolding("AMZN", 100, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    # Step 1: Build the portfolio
    portfolio_df = calculate_portfolio_weights(
        holdings, prices
    )

    # Step 2: Simulate Amazon dropping 30%
    scenario_df = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30,
                "GOOGL": -0.10,}
    )

    # Step 3: Calculate unhedged portfolio P&L
    unhedged_pnl = scenario_df["pnl"].sum()

    # Step 4: Calculate the Amazon put hedge
    # TODO: Call compare_protective_put()
    # using the hypothetical Amazon parameters
    amazon_row = scenario_df.loc[
        scenario_df["ticker"] == "AMZN"
        ].iloc[0]

    expiry_price = amazon_row["expiry_price"]
    shares = int(amazon_row["shares"])
    put_hedge_dict = compare_protective_put(current_price=prices["AMZN"],
                                            expiry_price=expiry_price, # expiry price
                                            shares=shares,
                                            strike_price=230,
                                            premium_per_share=8)

    # Step 5: Calculate hedged portfolio P&L
    hedged_portfolio_pnl = (
            unhedged_pnl
            + put_hedge_dict["put_payoff"]
            - put_hedge_dict["premium_cost"]
    )

    # Step 6: Verify hedged P&L
    assert unhedged_pnl == pytest.approx(-8500)
    assert hedged_portfolio_pnl == pytest.approx(-3800)


def test_analyze_portfolio_hedge():
    holdings = [
        StockHolding("AMZN", 100, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {"AMZN": 250, "GOOGL": 200}

    portfolio_df = calculate_portfolio_weights(
        holdings, prices
    )

    scenario_df = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30, "GOOGL": -0.10}
    )

    result = analyze_portfolio_hedge(
        scenario_df=scenario_df,
        hedged_ticker="AMZN",
        strike_price=230,
        premium_per_share=8
    )

    assert result["unhedged_pnl"] == pytest.approx(-8500)
    assert result["hedged_pnl"] == pytest.approx(-3800)
    assert result["put_payoff"] == pytest.approx(5500)
    assert result["premium_cost"] == pytest.approx(800)
