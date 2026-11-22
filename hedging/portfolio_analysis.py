from collections import defaultdict

import pandas as pd

from hedging.options import purchase_price_validation
from hedging.portfolio import StockHolding

def calculate_portfolio_weights(
    holdings: list[StockHolding],
    current_prices: dict[str, float]
) -> pd.DataFrame:

    if not holdings:
        raise ValueError("Portfolio cannot be empty")

    # Loop through holdings and create one
    # dictionary per stock.
    rows = []
    for holding in holdings:
        row = {
            "ticker": holding.ticker,
            "shares": holding.shares,
            "purchase_price": holding.purchase_price,
            "current_price": current_prices[holding.ticker],
            "market_value": holding.market_value(current_prices[holding.ticker])
        }
        rows.append(row)
    df = pd.DataFrame(rows)

    # Calculate total market value.
    total_market_value = df["market_value"].sum()

    # Calculate portfolio_weight.
    df['portfolio_weight'] = df['market_value'] / total_market_value

    return df


def calculate_concentration_metrics(
    portfolio_df: pd.DataFrame
) -> dict:
    """
    Calculate concentration metrics from a portfolio DataFrame.

    Expected column:
        portfolio_weight

    Returns:
        largest_weight
        top_two_weight
        hhi
    """
    return {'largest_weight': portfolio_df["portfolio_weight"].max(),
            'top_two_weight': portfolio_df["portfolio_weight"].nlargest(2).sum(),
            'hhi': (portfolio_df["portfolio_weight"] ** 2).sum()}


if __name__ == "__main__":
    holdings = [
        StockHolding("AMZN", 100, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    prices = {"AMZN": 250, "GOOGL": 200}

    df = calculate_portfolio_weights(holdings, prices)
    print(df)
