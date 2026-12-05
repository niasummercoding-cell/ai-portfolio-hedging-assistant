"""Compare protective puts at one hypothetical expiration scenario."""

import pandas as pd

from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge


def compare_put_strategies(
    scenario_df: pd.DataFrame,
    hedged_ticker: str,
    candidates: list[dict]
) -> pd.DataFrame:
    """
    Compare user-selected contract alternatives using the existing engine.

    Each candidate contains strategy, strike_price, premium_per_share,
    and contracts. All candidates share the same underlying scenario.
    """
    rows = []

    for candidate in candidates:
        put = PutContract(
            strike_price=float(candidate["strike_price"]),
            premium_per_share=float(candidate["premium_per_share"]),
            contracts=int(candidate["contracts"])
        )

        result = analyze_portfolio_contract_hedge(
            scenario_df=scenario_df,
            hedged_ticker=hedged_ticker,
            put=put
        )

        rows.append({
            "strategy": candidate["strategy"],
            "contracts": put.contracts,
            "strike_price": put.strike_price if put.contracts else None,
            "premium_per_share": put.premium_per_share if put.contracts else 0.0,
            "covered_shares": result["covered_shares"],
            "premium_cost": result["premium_cost"],
            "put_payoff": result["put_payoff"],
            "unhedged_pnl": result["unhedged_pnl"],
            "hedged_pnl": result["hedged_pnl"],
            "net_hedging_impact": (
                result["hedged_pnl"] - result["unhedged_pnl"]
            )
        })

    return pd.DataFrame(rows)
