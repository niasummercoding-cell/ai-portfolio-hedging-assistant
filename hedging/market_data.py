
import math
import pandas as pd
import yfinance as yf


def get_latest_price(ticker: str) -> dict:
    """
    Retrieve the latest available daily stock price
    and its associated trading date.
    """

    ticker = ticker.strip().upper()

    if not ticker:
        raise ValueError("Ticker cannot be empty")

    stock = yf.Ticker(ticker)

    history = stock.history(
        period="5d",
        interval="1d",
        auto_adjust=False
    )

    if history.empty:
        raise ValueError(
            f"No market data available for {ticker}"
        )

    valid_prices = history["Close"].dropna()

    if valid_prices.empty:
        raise ValueError(
            f"No valid closing prices for {ticker}"
        )

    latest_price = float(valid_prices.iloc[-1])

    if not math.isfinite(latest_price) or latest_price <= 0:
        raise ValueError("Invalid market price")

    return {
        "ticker": ticker,
        "price": latest_price,
        "as_of_date": valid_prices.index[-1].date().isoformat(),
        "source": "Yahoo Finance via yfinance",
        "price_type": "latest_available_daily_bar"
    }


def get_option_expirations(ticker: str) -> list[str]:
    """
    Retrieve available option expiration dates.
    """

    ticker = ticker.strip().upper()

    if not ticker:
        raise ValueError("Ticker cannot be empty")

    stock = yf.Ticker(ticker)

    expirations = list(stock.options)

    if not expirations:
        raise ValueError(
            f"No option expirations available for {ticker}"
        )

    return expirations


def get_put_chain(
    ticker: str,
    expiration: str
) -> pd.DataFrame:
    """
    Retrieve available put contracts for a stock
    and a specified expiration date.
    """

    ticker = ticker.strip().upper()

    if not ticker:
        raise ValueError("Ticker cannot be empty")

    stock = yf.Ticker(ticker)

    chain = stock.option_chain(expiration)

    puts = chain.puts

    if puts is None or puts.empty:
        raise ValueError(
            f"No put options available for "
            f"{ticker} on {expiration}"
        )

    columns = [
        "contractSymbol",
        "strike",
        "bid",
        "ask",
        "lastPrice",
        "lastTradeDate",
        "volume",
        "openInterest",
        "impliedVolatility",
        "inTheMoney",
        "contractSize",
        "currency"
    ]

    puts_df = puts[columns].copy()

    puts_df["ticker"] = ticker
    puts_df["expiration"] = expiration

    # Calculate midpoint only for usable bid/ask quotes
    valid_quotes = (
        (puts_df["bid"] > 0)
        & (puts_df["ask"] >= puts_df["bid"])
    )

    puts_df["mid_price"] = (
        (puts_df["bid"] + puts_df["ask"]) / 2
    ).where(valid_quotes)

    return puts_df.sort_values("strike").reset_index(drop=True)


def get_historical_prices(
    tickers: list[str],
    period: str = "1y"
) -> pd.DataFrame:
    """
    Retrieve historical adjusted daily stock prices.
    """

    price_series = []

    if not tickers:
        raise ValueError("At least one ticker is required")

    today = pd.Timestamp.now(
        tz="America/New_York"
    ).normalize().tz_localize(None)

    for ticker in tickers:

        ticker = ticker.strip().upper()

        stock = yf.Ticker(ticker)

        history = stock.history(
            period=period,
            interval="1d",
            auto_adjust=True
        )

        if history.empty:
            raise ValueError(
                f"No historical prices available for {ticker}"
            )

        close = history["Close"].copy()

        # Normalize trading dates
        close.index = (
            pd.DatetimeIndex(close.index)
            .tz_localize(None)
            .normalize()
        )

        # Exclude today's potentially incomplete daily bar
        close = close.loc[close.index < today]

        price_series.append(close.rename(ticker))

    prices_df = pd.concat(
        price_series,
        axis=1,
        join="outer"
    ).sort_index()

    return prices_df
