import math
import pandas as pd


def simulate_portfolio_shock(
    portfolio_df: pd.DataFrame,
    shocks: dict[str, float]
) -> pd.DataFrame:
    """
    Simulate stock price changes.

    portfolio_df:
        DataFrame with ticker, shares, current_price and market_value.

    shocks:
        Dictionary of percentage changes.
        Example: {"AMZN": -0.30}

    Stocks not specified in shocks remain unchanged.
    """

    # input validity check
    for ticker, shock in shocks.items():
        if (
                isinstance(shock, bool)
                or not isinstance(shock, (int, float))
                or not math.isfinite(shock)
                or shock < -1.0
        ):
            raise ValueError(f"Invalid shock for {ticker}: {shock}")

    # Copy portfolio_df to avoid modifying the original DataFrame.
    df = portfolio_df.copy()

    # Create a shock column using each stock's ticker.
    df['shock'] = df['ticker'].map(shocks).fillna(0)

    # Calculate expiry new prices.
    df['expiry_price'] = df['current_price'] * (1 + df['shock'])

    # Calculate expiry market values.
    df['expiry_market_value'] = df['expiry_price'] * df['shares']

    # Calculate profit/loss per holding.
    df['pnl'] = df['expiry_market_value'] - df['market_value']

    # Return the resulting DataFrame.
    return df
