import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.llm_tools import HEDGE_TOOL, simulate_hedge_scenario


def main():

    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    client = OpenAI()

    # 1. Create the hypothetical portfolio
    holdings = [
        StockHolding("AMZN", 150, 200),
        StockHolding("GOOGL", 50, 180)
    ]

    current_prices = {
        "AMZN": 250,
        "GOOGL": 200
    }

    portfolio_df = calculate_portfolio_weights(
        holdings, current_prices
    )

    instructions = """
    You are an educational portfolio risk assistant.
    Use the available tool for hypothetical hedge calculations.
    Base numerical explanations on the tool results.
    Do not invent market prices or recommend trades.
    Explain the limitations of the scenario.
    """

    messages = [
        {
            "role": "user",
            "content": (
                "What happens if Amazon expires at $150 "
                "and I have two protective put contracts?"
            )
        }
    ]

    # 2. First API request: obtain the function call
    response = client.responses.create(
        model="gpt-6-luna",
        instructions=instructions,
        input=messages,
        tools=[HEDGE_TOOL],
        tool_choice="required",
        parallel_tool_calls=False
    )

    # Preserve the model's response items
    messages.extend(response.output)

    # 3. Execute the requested function
    for item in response.output:

        if item.type != "function_call":
            continue

        arguments = json.loads(item.arguments)

        print("Function:", item.name)
        print("Arguments:", arguments)

        if item.name == "simulate_hedge_scenario":

            try:
                result = simulate_hedge_scenario(
                    portfolio_df=portfolio_df,
                    hedged_ticker="AMZN",
                    strike_price=230,
                    premium_per_share=8,
                    expiry_price=arguments["expiry_price"],
                    contracts=arguments["contracts"],
                    other_shocks={"GOOGL": -0.10}
                )

            except ValueError as error:
                result = {"error": str(error)}

        else:
            result = {"error": "Unsupported function"}

        print("Tool result:", result)

        # 4. Attach the result to the conversation
        messages.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(result, allow_nan=False)
        })

    # 5. Second API request: generate the explanation
    final_response = client.responses.create(
        model="gpt-6-luna",
        instructions=instructions,
        input=messages,
        tools=[HEDGE_TOOL],
        tool_choice="none"
    )

    print("\nFinal AI explanation:\n")
    print(final_response.output_text)


if __name__ == "__main__":
    main()