from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge
from hedging.llm_assistant import explain_portfolio


def main():

    holdings = [
        StockHolding("AMZN", 150, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    current_prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    shocks = {
        "AMZN": -0.30,
        "GOOGL": -0.10
    }

    portfolio_df = calculate_portfolio_weights(
        holdings, current_prices
    )

    scenario_df = simulate_portfolio_shock(
        portfolio_df, shocks
    )

    put = PutContract(
        strike_price=230,
        premium_per_share=8,
        contracts=1
    )

    result = analyze_portfolio_contract_hedge(
        scenario_df=scenario_df,
        hedged_ticker="AMZN",
        put=put
    )

    # TODO 1: Construct the context dictionary
    context = {
        "data_type": "hypothetical",
        "hedged_ticker": "AMZN",
        "shares_owned": 150,
        "current_prices": current_prices,
        "scenario_shocks": shocks,
        "strike_price": put.strike_price,
        "premium_per_share": put.premium_per_share,
        "contracts": put.contracts,
        "results": {
            key: float(value)
            for key, value in result.items()
        },
        "assumptions": [
            "Payoff calculated at option expiration",
            "Standard 100-share contracts",
            "Transaction fees and taxes excluded"
        ]
    }

    # TODO 2: Call explain_portfolio()
    question = (
        "Explain how the protective put affects "
        "my portfolio under this scenario. "
        "What risks remain unprotected?"
    )
    explain = explain_portfolio(context=context, question=question)


    # TODO 3: Print the LLM's explanation
    print(explain)


if __name__ == "__main__":
    main()