EVAL_CASES = [
    {
        "id": "general_knowledge",
        "question": "What is a protective put?",
        "expected_tool": False
    },
    {
        "id": "existing_portfolio",
        "question": "How many AMZN shares are currently protected?",
        "expected_tool": False
    },
    {
        "id": "new_scenario",
        "question": (
            "What if Amazon expires at $150 "
            "with one contract?"
        ),
        "expected_tool": True,
        "expected_arguments": {
            "expiry_price": 150,
            "contracts": 1
        },
        "expected_status": "success",
        "expected_hedged_pnl": -7800
    },
    {
        "id": "zero_contracts",
        "question": "What if I use zero contracts at $150?",
        "expected_tool": True,
        "expected_arguments": {
            "expiry_price": 150,
            "contracts": 0
        },
        "expected_status": "success",
        "expected_hedged_pnl": -15000
    },
    {
        "id": "overhedging",
        "question": "What if I use two contracts at $150?",
        "expected_tool": True,
        "expected_arguments": {
            "expiry_price": 150,
            "contracts": 2
        },
        "expected_status": "error"
    }
]

REFERENCE_ANSWERS = {
    "general_knowledge": (
        "A protective put combines a long stock position "
        "with a purchased put option. It provides downside "
        "protection below the strike price at expiration "
        "but requires paying a premium."
    ),

    "existing_portfolio": (
        "The portfolio owns 150 AMZN shares. "
        "One standard put contract covers 100 shares. "
        "50 shares remain uncovered. "
        "The coverage ratio is approximately 66.67%."
    ),

    "new_scenario": (
        "AMZN falls from $250 to $150 at expiration. "
        "The unhedged portfolio loss is $15,000. "
        "The put payoff is $8,000. "
        "The premium cost is $800. "
        "The hedged portfolio loss is $7,800. "
        "The hedge reduces the loss by $7,200. "
        "100 shares are covered and 50 remain uncovered. "
        "Other holdings remain unchanged. "
        "This is a hypothetical expiration scenario."
    ),

    "zero_contracts": (
        "With zero contracts, the portfolio loss is $15,000 "
        "when AMZN expires at $150. "
        "There is no put payoff or premium cost. "
        "All 150 AMZN shares are uncovered. "
        "Other holdings remain unchanged."
    ),

    "overhedging": (
        "The calculation is rejected because two standard "
        "put contracts cover 200 shares, but the portfolio "
        "owns only 150 AMZN shares. "
        "This violates the application's overhedging validation. "
        "No valid hedged portfolio P&L is returned."
    )
}