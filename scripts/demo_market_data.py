
import pandas as pd

from hedging.market_data import get_latest_price


def main():
    tickers = ["AMZN", "GOOGL", "NVDA", "AMD", "UBER"]
    results = []

    # and print it
    for ticker in tickers:
        results.append(get_latest_price(ticker))

    stock_df = pd.DataFrame(results, columns=["ticker", "price", "as_of_date", "source", "price_type"])
    print(stock_df.to_string(index=False))

if __name__ == "__main__":
    main()
