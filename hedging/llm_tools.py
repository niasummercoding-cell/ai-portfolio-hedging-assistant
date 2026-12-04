import math
import pandas as pd
import numpy as np

from hedging.contracts import PutContract
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.hedge_analysis import analyze_portfolio_contract_hedge


def simulate_hedge_scenario(
    portfolio_df: pd.DataFrame,
    hedged_ticker: str,
    strike_price: float,
    premium_per_share: float,
    expiry_price: float,
    contracts: int,
    other_shocks: dict[str, float] | None = None
) -> dict:
    """
    Calculate a hypothetical contract-based portfolio hedge
    at option expiration.
    """

    # Validate model-supplied arguments
    if (
        isinstance(expiry_price, bool)
        or not isinstance(expiry_price, (int, float))
        or not math.isfinite(expiry_price)
        or expiry_price < 0
    ):
        raise ValueError("Invalid expiration price")

    if type(contracts) is not int or contracts < 0:
        raise ValueError("Contracts must be a nonnegative integer")

    # Find the selected stock
    matches = portfolio_df.loc[
        portfolio_df["ticker"] == hedged_ticker
    ]

    if len(matches) != 1:
        raise ValueError("Expected exactly one matching holding")

    row = matches.iloc[0]

    current_price = float(row["current_price"])
    shares_owned = int(row["shares"])

    max_contracts = (
        shares_owned // PutContract.CONTRACT_MULTIPLIER
    )

    if contracts > max_contracts:
        raise ValueError("Put coverage exceeds shares owned")

    # TODO 1: Calculate the new stock price shock
    shock = expiry_price / current_price - 1.0
    # TODO 2: Combine it with other_shocks
    shocks = {
        **other_shocks,
        hedged_ticker: shock
    }

    # TODO 3: Run simulate_portfolio_shock()
    scenario_df = simulate_portfolio_shock(
        portfolio_df=portfolio_df,
        shocks=shocks
    )

    # TODO 4: Create a PutContract object
    put = PutContract(
        strike_price=strike_price,
        premium_per_share=premium_per_share,
        contracts=contracts
    )

    # TODO 5: Call analyze_portfolio_contract_hedge()
    result = analyze_portfolio_contract_hedge(
        scenario_df=scenario_df,
        hedged_ticker=hedged_ticker,
        put=put
    )

    # TODO 6: Return the result dictionary
    # Convert numpy/pandas numbers to Python floats
    return {
        key: value.item() if isinstance(value, np.generic) else value
        for key, value in result.items()
    }

HEDGE_TOOL = {
    "type": "function",
    "name": "simulate_hedge_scenario",
    "description": (
        "Calculate hypothetical portfolio P&L at option "
        "expiration for a new stock expiration price "
        "and number of protective put contracts. "
        "This tool does not execute trades."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "expiry_price": {
                "type": "number",
                "description": (
                    "Hypothetical stock price at expiration in USD"
                )
            },
            "contracts": {
                "type": "integer",
                "description": (
                    "Total number of protective put contracts"
                )
            }
        },
        "required": [
            "expiry_price",
            "contracts"
        ],
        "additionalProperties": False
    },
    "strict": True
}