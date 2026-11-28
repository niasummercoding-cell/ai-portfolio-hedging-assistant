
import pandas as pd

from hedging.options import protective_put_pnl
from hedging.contracts import PutContract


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

def analyze_partial_hedge(
    current_price: float,
    expiry_price: float,
    shares: int,
    put: PutContract
) -> dict:
    """
    Analyze a stock holding partially protected
    by put option contracts at expiration.
    """

    # Calculate stock P&L
    stock_pnl = (expiry_price - current_price) * shares

    covered_shares = put.covered_shares()

    if covered_shares > shares:
        raise ValueError(
            "Put coverage cannot exceed shares owned."
        )

    uncovered_shares = shares - covered_shares

    put_payoff = put.payoff(expiry_price=expiry_price)

    hedged_pnl = stock_pnl + put_payoff - put.premium_cost()

    # Return a dictionary with:
    return {"stock_pnl": stock_pnl,
            "covered_shares": put.covered_shares(),
            "uncovered_shares": uncovered_shares,
            "put_payoff": put_payoff,
            "premium_cost": put.premium_cost(),
            "hedged_pnl": hedged_pnl}


def analyze_portfolio_contract_hedge(
    scenario_df: pd.DataFrame,
    hedged_ticker: str,
    put: PutContract
) -> dict:
    """
    Analyze portfolio P&L with a partial
    protective put hedge.
    """

    # TODO 1:
    # Select exactly one row for hedged_ticker.
    # Reject missing or duplicate matches.
    rows = scenario_df.loc[scenario_df["ticker"] == hedged_ticker]
    if len(rows) != 1:
        raise ValueError()

    # TODO 2:
    # Calculate unhedged portfolio P&L.
    hedged_row = rows.iloc[0]
    unhedged_portfolio_pnl = scenario_df['pnl'].sum()

    # TODO 3:
    # Call analyze_partial_hedge()
    # using the selected stock's:
    # current_price, expiry_price, shares, put
    partial_result = analyze_partial_hedge(current_price=hedged_row["current_price"],
                                               expiry_price=hedged_row["expiry_price"],
                                               shares=int(hedged_row["shares"]),
                                               put=put)

    # TODO 4:
    # Calculate hedged portfolio P&L.
    # Avoid counting the selected stock's loss twice.
    hedged_portfolio_pnl = (
            unhedged_portfolio_pnl
            - partial_result["stock_pnl"]
            + partial_result["hedged_pnl"]
    )

    # TODO 5:

    return {'unhedged_pnl': unhedged_portfolio_pnl,
            'hedged_pnl': hedged_portfolio_pnl,
            'covered_shares': partial_result["covered_shares"],
            'uncovered_shares': partial_result["uncovered_shares"],
            'premium_cost': partial_result["premium_cost"],
            'put_payoff': partial_result["put_payoff"]}

