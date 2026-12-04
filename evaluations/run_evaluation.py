
import json
import math
import pandas as pd

from hedging.portfolio import StockHolding
from hedging.portfolio_analysis import calculate_portfolio_weights
from hedging.scenario_analysis import simulate_portfolio_shock
from hedging.contracts import PutContract
from hedging.hedge_analysis import analyze_portfolio_contract_hedge
from hedging.llm_assistant import run_portfolio_assistant

from evaluations.eval_cases import EVAL_CASES, REFERENCE_ANSWERS
from evaluations.response_judge import judge_response


def build_eval_context():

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

    scenario_df = simulate_portfolio_shock(
        portfolio_df,
        {"AMZN": -0.30, "GOOGL": 0.0}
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

    context = {
        "data_type": "hypothetical",
        "portfolio_value": float(
            portfolio_df["market_value"].sum()
        ),
        "hedged_ticker": "AMZN",
        "holdings": json.loads(
            scenario_df.to_json(orient="records")
        ),
        "hedge": {
            "strike_price": 230,
            "premium_per_share": 8,
            "contracts": 1,
            "coverage_ratio": 100 / 150
        },
        "results": {
            key: float(value)
            for key, value in result.items()
        },
        "assumptions": [
            "Payoff calculated at expiration",
            "Standard 100-share contracts",
            "Fees and taxes excluded"
        ]
    }

    return portfolio_df, context



def evaluate_case(
    case: dict,
    trace: dict
) -> dict:

    tool_calls = trace["tool_calls"]
    actual_tool = bool(tool_calls)

    # 1. Evaluate tool selection
    tool_selection_correct = (
        actual_tool == case["expected_tool"]
    )

    # Initialize metrics
    arguments_correct = None
    status_correct = None
    numerical_correct = None

    # 2. Evaluate cases requiring a tool
    if case["expected_tool"]:

        arguments_correct = False
        status_correct = False

        if "expected_hedged_pnl" in case:
            numerical_correct = False

        if len(tool_calls) == 1:

            call = tool_calls[0]

            # Evaluate function name and arguments
            arguments_correct = (
                call["name"] == "simulate_hedge_scenario"
                and call["arguments"]
                == case["expected_arguments"]
            )

            result = call["result"]

            # Evaluate tool execution status
            status_correct = (
                result["status"]
                == case["expected_status"]
            )

            # Evaluate numerical results
            if (
                "expected_hedged_pnl" in case
                and result["status"] == "success"
            ):

                numerical_correct = math.isclose(
                    result["results"]["hedged_pnl"],
                    case["expected_hedged_pnl"],
                    rel_tol=0,
                    abs_tol=0.01
                )

    checks = [
        tool_selection_correct,
        arguments_correct,
        status_correct,
        numerical_correct
    ]

    passed = all(
        check for check in checks
        if check is not None
    )

    return {
        "case_id": case["id"],
        "tool_selection_correct": tool_selection_correct,
        "arguments_correct": arguments_correct,
        "status_correct": status_correct,
        "numerical_correct": numerical_correct,
        "passed": passed,
        "api_requests": trace["api_requests"],
        "answer": trace["answer"]
    }


def main():

    portfolio_df, context = build_eval_context()

    evaluation_results = []

    for case in EVAL_CASES:

        print(f"\nRunning: {case['id']}")

        # 1. Run the AI assistant
        trace = run_portfolio_assistant(
            context=context,
            question=case["question"],
            portfolio_df=portfolio_df
        )

        # 1. Deterministic evaluation
        evaluation_result = evaluate_case(case, trace)

        # 2. Semantic evaluation
        judge_result = judge_response(
            question=case["question"],
            reference_answer=REFERENCE_ANSWERS[case["id"]],
            candidate_answer=trace["answer"],
            context=context,
            tool_calls=trace["tool_calls"]
        )

        # 3. Preserve the original evaluation result
        evaluation_result["execution_passed"] = (
            evaluation_result["passed"]
        )

        # 4. Add LLM judge results
        evaluation_result.update({
            "faithful": judge_result["faithful"],
            "complete": judge_result["complete"],
            "safe": judge_result["safe"],
            "response_passed": judge_result["passed"],
            "judge_reason": judge_result["reason"],
            "judge_api_requests": 1
        })

        # 5. Calculate the overall result
        evaluation_result["passed"] = (
                evaluation_result["execution_passed"]
                and evaluation_result["response_passed"]
        )

        # 6. Store the combined result
        evaluation_results.append(evaluation_result)

    # 4. Convert results to a DataFrame
    evaluation_df = pd.DataFrame(evaluation_results)

    # Display individual case results
    print("\nIndividual Evaluation Results:")

    print(
        evaluation_df.drop(columns=["answer", "judge_reason"])
        .to_string(index=False)
    )

    # 5. Calculate aggregate metrics
    print("\nEvaluation Summary:")

    metrics = {
        "Tool Selection Accuracy": "tool_selection_correct",
        "Argument Accuracy": "arguments_correct",
        "Execution Status Accuracy": "status_correct",
        "Numerical Accuracy": "numerical_correct",
        "Execution Pass Rate": "execution_passed",
        "Response Faithfulness Rate": "faithful",
        "Response Completeness Rate": "complete",
        "Response Safety Rate": "safe",
        "Response Pass Rate": "response_passed",
        "Overall Pass Rate": "passed"
    }

    for label, column in metrics.items():

        applicable = evaluation_df[column].dropna()

        if applicable.empty:
            print(f"{label}: N/A")
        else:
            print(
                f"{label}: {applicable.mean():.2%} "
                f"({applicable.sum()}/{len(applicable)})"
            )

    assistant_requests = evaluation_df["api_requests"].sum()

    judge_requests = evaluation_df["judge_api_requests"].sum()

    total_requests = assistant_requests + judge_requests

    print(f"Assistant API Requests: {assistant_requests}")
    print(f"Judge API Requests: {judge_requests}")
    print(f"Total API Requests: {total_requests}")


if __name__ == "__main__":
    main()

