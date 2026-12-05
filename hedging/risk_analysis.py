import numpy as np
import pandas as pd


TRADING_DAYS = 252


def calculate_daily_returns(
    prices_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate daily percentage returns from historical prices.
    """

    valid_prices = prices_df.sort_index().where(
        np.isfinite(prices_df) & (prices_df > 0)
    )

    returns_df = valid_prices.pct_change(
        fill_method=None
    ).dropna()

    if len(returns_df) < 2:
        raise ValueError(
            "Insufficient historical return observations"
        )

    return returns_df


def calculate_portfolio_returns(
    returns_df: pd.DataFrame,
    weights: pd.Series
) -> pd.Series:
    """
    Calculate hypothetical historical portfolio returns
    using constant portfolio weights.
    """

    if (
        not weights.index.is_unique
        or set(weights.index) != set(returns_df.columns)
    ):
        raise ValueError(
            "Portfolio weights must match the return columns"
        )

    weights = weights.reindex(returns_df.columns)

    if not np.isfinite(weights).all():
        raise ValueError("Weights must be finite")

    if (weights < 0).any():
        raise ValueError("Weights cannot be negative")

    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Portfolio weights must sum to 1")

    return returns_df.dot(weights).rename("portfolio")


def calculate_historical_risk(
    returns_df: pd.DataFrame,
    weights: pd.Series
) -> dict:
    """
    Calculate historical volatility and correlation metrics.
    """

    portfolio_returns = calculate_portfolio_returns(
        returns_df,
        weights
    )

    return {
        "stock_volatility": (
            returns_df.std() * np.sqrt(TRADING_DAYS)
        ),

        "portfolio_volatility": float(
            portfolio_returns.std() * np.sqrt(TRADING_DAYS)
        ),

        "correlation_matrix": returns_df.corr(),

        "portfolio_returns": portfolio_returns
    }

def calculate_downside_risk(
    portfolio_returns: pd.Series,
    portfolio_value: float,
    confidence: float = 0.95
) -> dict:
    """
    Estimate one-day historical downside risk.
    """

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")

    if not np.isfinite(portfolio_value) or portfolio_value <= 0:
        raise ValueError("Portfolio value must be positive and finite")

    if (
        len(portfolio_returns) < 2
        or not np.isfinite(portfolio_returns).all()
    ):
        raise ValueError("Invalid historical portfolio returns")

    # Convert returns into losses
    losses = -portfolio_returns

    # Historical VaR
    var_pct = float(losses.quantile(confidence))

    # Empirical tail-average estimate of Expected Shortfall
    tail_losses = losses[losses >= var_pct]

    es_pct = float(tail_losses.mean())

    return {
        "confidence": confidence,
        "var_pct": var_pct,
        "var_dollar": var_pct * portfolio_value,
        "es_pct": es_pct,
        "es_dollar": es_pct * portfolio_value
    }

def historical_stress_test(
    returns_df: pd.DataFrame,
    weights: pd.Series,
    portfolio_value: float,
    n: int = 5
) -> pd.DataFrame:
    """
    Identify the worst historical daily portfolio scenarios.
    """

    if n < 1:
        raise ValueError("Number of scenarios must be positive")

    if not np.isfinite(portfolio_value) or portfolio_value <= 0:
        raise ValueError("Portfolio value must be positive and finite")

    portfolio_returns = calculate_portfolio_returns(
        returns_df,
        weights
    )

    stress_df = returns_df.copy()

    stress_df["portfolio_return"] = portfolio_returns

    stress_df["portfolio_pnl"] = (
        portfolio_returns * portfolio_value
    )

    return stress_df.nsmallest(
        n,
        "portfolio_return"
    )