from hedging.options import protective_put_pnl
import pandas as pd

def compare_protective_put(
    current_price: float,
    expiry_price: float, # expiry price
    shares: int,
    strike_price: float,
    premium_per_share: float
) -> dict:
    """
    Compare unhedged and hedged stock P&L from current price to option expiration.

    Assume puts cover all shares.
    """

    # Calculate stock P&L
    stock_pnl = (expiry_price - current_price) * shares

    # Calculate put payoff at expiration
    put_payoff = max(strike_price - expiry_price, 0) * shares

    # Calculate total premium cost
    premium_cost = premium_per_share * shares

    # Calculate hedged P&L
    hedged_pnl = protective_put_pnl(
        purchase_price=current_price,
        expiry_price=expiry_price,
        strike_price=strike_price,
        premium_per_share=premium_per_share,
        shares=shares
    )

    # Return a dictionary containing:
    # stock_pnl, put_payoff, premium_cost, and hedged_pnl
    return {"stock_pnl": stock_pnl,
            "put_payoff": put_payoff,
            "premium_cost": premium_cost,
            "hedged_pnl": hedged_pnl}


def analyze_portfolio_hedge(
    scenario_df: pd.DataFrame,
    hedged_ticker: str,
    strike_price: float,
    premium_per_share: float
) -> dict:
    """
    Analyze one fully covered protective put within a simulated stock portfolio.
    """

    # TODO 1: Find the row corresponding to hedged_ticker.
    # Reject missing or duplicate matches.(don't know how to implement this)
    matches = scenario_df.loc[
        scenario_df["ticker"] == hedged_ticker
        ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one holding for {hedged_ticker}, "
            f"found {len(matches)}"
        )

    hedged_row = matches.iloc[0]

    # TODO 2: Calculate total unhedged P&L.
    unhedged_pnl = scenario_df['pnl'].sum()

    # TODO 3: Call compare_protective_put()
    # using the selected stock's information.
    hedged_dict = compare_protective_put(current_price=hedged_row["current_price"],
                                         expiry_price=hedged_row["expiry_price"],  # expiry price
                                         shares=int(hedged_row["shares"]),
                                         strike_price=strike_price,
                                         premium_per_share=premium_per_share)

    # TODO 4: Calculate total hedged portfolio P&L.
    hedged_pnl = (
            unhedged_pnl
            + hedged_dict["put_payoff"]
            - hedged_dict["premium_cost"]
    )

    # TODO 5: Return a dictionary with:
    return {"unhedged_pnl": unhedged_pnl,
            "hedged_pnl": hedged_pnl,
            "put_payoff": hedged_dict["put_payoff"],
            "premium_cost": hedged_dict["premium_cost"]}
