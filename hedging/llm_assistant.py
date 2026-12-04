import json
import pandas as pd

from hedging.llm_tools import HEDGE_TOOL, simulate_hedge_scenario
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


def explain_portfolio(
    context: dict,
    question: str,
    history: list[dict[str, str]] | None = None
) -> str:
    """
    Explain portfolio analysis results with
    conversational context.
    """

    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    client = OpenAI()

    instructions = """
    You are an educational portfolio risk assistant.

    Follow these rules:
    1. Base financial explanations on the current portfolio data.
    2. Do not invent prices, premiums, or financial results.
    3. Explain the cost and limitations of hedging.
    4. Distinguish hypothetical scenarios from predictions.
    5. Do not provide personalized investment recommendations.
    6. If information is missing, acknowledge it.
    7. Use conversation history to understand follow-up questions.
    8. Prioritize current financial data over previous answers.
    """

    # Provide the current portfolio data
    messages = [
        {
            "role": "user",
            "content": (
                "Current portfolio analysis data:\n"
                + json.dumps(context, indent=2, allow_nan=False)
            )
        }
    ]

    # Include up to three previous conversation turns
    if history:
        messages.extend(history[-6:])

    # Add the latest user question
    messages.append({
        "role": "user",
        "content": question
    })

    response = client.responses.create(
        model="gpt-6-luna",
        instructions=instructions,
        input=messages
    )

    return response.output_text



def run_portfolio_assistant(
        context: dict,
        question: str,
        portfolio_df: pd.DataFrame,
        history: list[dict[str, str]] | None = None
) -> dict:

    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    client = OpenAI()

    instructions = """
    You are an educational portfolio risk assistant.

    1. Use supplied portfolio data to explain existing results.
    2. Use the available tool for new hypothetical calculations.
    3. Do not invent prices or financial results.
    4. If a tool returns an error, explain its specific cause.
    5. Do not claim that supplied information is missing.
    6. Distinguish hypothetical scenarios from predictions.
    7. Do not recommend trades.
    8. Use conversation history to understand follow-up questions.
    9. Use tool results for newly requested scenarios.
    10. Ask for clarification if necessary scenario parameters
        cannot be determined from the user's question or context.
    """

    messages = [
        {
            "role": "user",
            "content": (
                "Current portfolio analysis data:\n"
                + json.dumps(context, indent=2, allow_nan=False)
            )
        }
    ]

    if history:
        messages.extend(history[-6:])

    messages.append({
        "role": "user",
        "content": question
    })

    # First API request: allow the model to decide
    # whether a tool is necessary.
    response = client.responses.create(
        model="gpt-6-luna",
        instructions=instructions,
        input=messages,
        tools=[HEDGE_TOOL],
        tool_choice="auto",
        parallel_tool_calls=False
    )

    tool_calls = [
        item for item in response.output
        if item.type == "function_call"
    ]

    # No calculation needed
    if not tool_calls:
        print("No tool requested")

        return {
            "answer": response.output_text,
            "tool_calls": [],
            "api_requests": 1
        }

    # Preserve the model's tool request
    messages.extend(response.output)

    # Execute the requested calculation
    tool_trace = []
    for item in tool_calls:

        arguments = json.loads(item.arguments)

        print("Tool requested:", item.name)
        print("Arguments:", arguments)

        if item.name == "simulate_hedge_scenario":

            hedged_ticker = context["hedged_ticker"]

            # Preserve the scenario for other holdings
            other_shocks = {
                row["ticker"]: row["shock"]
                for row in context["holdings"]
                if row["ticker"] != hedged_ticker
            }

            try:
                result = simulate_hedge_scenario(
                    portfolio_df=portfolio_df,
                    hedged_ticker=hedged_ticker,
                    strike_price=context["hedge"]["strike_price"],
                    premium_per_share=context["hedge"]["premium_per_share"],
                    expiry_price=arguments["expiry_price"],
                    contracts=arguments["contracts"],
                    other_shocks=other_shocks
                )

                result = {
                    "status": "success",
                    "results": {
                        key: float(value)
                        for key, value in result.items()
                    }
                }

            except ValueError as error:
                result = {
                    "status": "error",
                    "error": str(error),
                    "requested_contracts": arguments["contracts"]
                }

        else:
            result = {
                "status": "error",
                "error": "Unsupported function"
            }

        tool_trace.append({
            "name": item.name,
            "arguments": arguments,
            "result": result
        })

        messages.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(result, allow_nan=False)
        })

    # Second API request: explain the tool result
    final_response = client.responses.create(
        model="gpt-6-luna",
        instructions=instructions,
        input=messages,
        tools=[HEDGE_TOOL],
        tool_choice="none"
    )

    return {
        "answer": final_response.output_text,
        "tool_calls": tool_trace,
        "api_requests": 2
    }

def explain_portfolio_with_tools(
    context: dict,
    question: str,
    portfolio_df: pd.DataFrame,
    history: list[dict[str, str]] | None = None
) -> str:

    result = run_portfolio_assistant(
        context=context,
        question=question,
        portfolio_df=portfolio_df,
        history=history
    )

    return result["answer"]