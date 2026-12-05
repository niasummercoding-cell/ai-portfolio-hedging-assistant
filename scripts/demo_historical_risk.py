import pandas as pd

from hedging.market_data import get_historical_prices
from hedging.risk_analysis import (
    calculate_daily_returns,
    calculate_historical_risk
)
from hedging.risk_analysis import (
    calculate_daily_returns,
    calculate_historical_risk,
    calculate_downside_risk,
    historical_stress_test
)


def main():

    # Illustrative portfolio weights
    weights = pd.Series({
        "AMZN": 0.50,
        "GOOGL": 0.20,
        "NVDA": 0.15,
        "AMD": 0.10,
        "UBER": 0.05
    })

    prices_df = get_historical_prices(
        tickers=weights.index.tolist(),
        period="1y"
    )

    returns_df = calculate_daily_returns(prices_df)

    results = calculate_historical_risk(
        returns_df,
        weights
    )

    print("\nHistorical Prices:")
    print(prices_df.tail())

    print("\nDaily Returns:")
    print(returns_df.tail())

    print("\nAnnualized Stock Volatility:")
    print(
        results["stock_volatility"].map(
            lambda x: f"{x:.2%}"
        )
    )

    print("\nAnnualized Portfolio Volatility:")
    print(f"{results['portfolio_volatility']:.2%}")

    print("\nCorrelation Matrix:")
    print(results["correlation_matrix"].round(2))

    print("\nNumber of Return Observations:")
    print(len(returns_df))

    # Illustrative portfolio value
    portfolio_value = 100000

    downside_risk = calculate_downside_risk(
        portfolio_returns=results["portfolio_returns"],
        portfolio_value=portfolio_value,
        confidence=0.95
    )

    print("\n95% Historical VaR:")
    print(f"Percentage: {downside_risk['var_pct']:.2%}")
    print(f"Dollar amount: ${downside_risk['var_dollar']:,.2f}")

    print("\n95% Expected Shortfall:")
    print(f"Percentage: {downside_risk['es_pct']:.2%}")
    print(f"Dollar amount: ${downside_risk['es_dollar']:,.2f}")

    stress_results = historical_stress_test(
        returns_df=returns_df,
        weights=weights,
        portfolio_value=portfolio_value,
        n=5
    )

    print("\nWorst Five Historical Trading Days:")
    print(stress_results.round(4).to_string())


if __name__ == "__main__":
    main()