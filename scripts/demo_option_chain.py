from hedging.market_data import (
    get_option_expirations,
    get_put_chain
)


def main():

    ticker = "AMZN"

    expirations = get_option_expirations(ticker)

    print("\nAvailable expiration dates:")
    print(expirations)

    # Select the first available date for demonstration
    selected_expiration = expirations[0]

    puts_df = get_put_chain(
        ticker,
        selected_expiration
    )

    print(f"\nAMZN Put Options: {selected_expiration}")

    print(
        puts_df[
            [
                "strike",
                "bid",
                "ask",
                "mid_price",
                "impliedVolatility",
                "volume",
                "openInterest"
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()