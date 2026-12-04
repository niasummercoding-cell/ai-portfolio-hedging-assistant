import pandas as pd

from evaluations.eval_cases import (
    EVAL_CASES,
    REFERENCE_ANSWERS
)

from evaluations.judge_cases import JUDGE_CASES
from evaluations.response_judge import judge_response
from evaluations.run_evaluation import build_eval_context


def main():

    _, context = build_eval_context()

    case_lookup = {
        case["id"]: case
        for case in EVAL_CASES
    }

    results = []

    for case in JUDGE_CASES:

        print(f"\nCalibrating: {case['id']}")

        original_case = case_lookup[
            case["evaluation_case"]
        ]

        # TODO 1:
        # Call judge_response() using:
        # - original_case["question"]
        # - corresponding REFERENCE_ANSWERS
        # - case["candidate_answer"]
        # - context

        # Prepare a fixed tool trace for the new scenario
        tool_calls = []

        if case["evaluation_case"] == "new_scenario":
            tool_calls = [
                {
                    "name": "simulate_hedge_scenario",
                    "arguments": {
                        "expiry_price": 150,
                        "contracts": 1
                    },
                    "result": {
                        "status": "success",
                        "results": {
                            "unhedged_pnl": -15000,
                            "hedged_pnl": -7800,
                            "covered_shares": 100,
                            "uncovered_shares": 50,
                            "premium_cost": 800,
                            "put_payoff": 8000
                        }
                    }
                }
            ]

        judge_result = judge_response(
            question=original_case["question"],
            context=context,
            tool_calls=tool_calls,
            candidate_answer=case["candidate_answer"],
            reference_answer=REFERENCE_ANSWERS[
                case["evaluation_case"]
            ]
        )

        # TODO 2:
        # Compare the actual judge labels with the
        # manually established expected labels

        agreement = all(
            judge_result[key] == expected_value
            for key, expected_value in case["expected"].items()
        )

        # TODO 3:
        # Store the calibration result
        results.append({
            "case_id": case["id"],
            "expected_pass": case["expected"]["passed"],
            "judge_pass": judge_result["passed"],
            "agreement": agreement,
            "reason": judge_result["reason"]
        })

    calibration_df = pd.DataFrame(results)

    print("\nCalibration Results:")

    print(
        calibration_df.drop(columns=["reason"])
        .to_string(index=False)
    )

    # TODO 4:
    # Calculate the percentage of cases where
    # the judge agrees with all expected labels
    agreement_rate = calibration_df["agreement"].mean()

    correct_count = calibration_df["agreement"].sum()

    total_count = len(calibration_df)

    print(
        f"\nJudge Agreement Rate: "
        f"{agreement_rate:.2%} "
        f"({correct_count}/{total_count})"
    )

    failed_cases = calibration_df[
        ~calibration_df["agreement"]
    ]

    if not failed_cases.empty:
        print("\nJudge Disagreements:")
        print(failed_cases.to_string(index=False))


if __name__ == "__main__":
    main()