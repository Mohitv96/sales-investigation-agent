"""Asks the agent questions with known answers and marks each one PASS or FAIL.

Run all:      python run_tests.py
Run first 5:  python run_tests.py 5
"""
import re
import sys

import pandas as pd

from agent import ask, tokens


def has(answer, value):
    """True if the value is in the answer as a full number or word."""
    return re.search(rf"(?<![\w.]){re.escape(value)}(?!\.?\w)", answer) is not None


def check(answer, must_include):
    """; means all of these are needed. / means any one of these is enough."""
    answer = answer.lower().replace(",", "").replace("\u2019", "'")
    return all(
        any(has(answer, value) for value in part.split("/"))
        for part in must_include.lower().split(";")
    )


if __name__ == "__main__":
    tests = pd.read_csv("test_questions.csv", dtype=str)
    if len(sys.argv) > 1:
        tests = tests.head(int(sys.argv[1]))

    results = []
    for number, test in enumerate(tests.itertuples(), 1):
        print(f"\n{number}. {test.question}")
        answer = ask(test.question)
        result = "PASS" if check(answer, test.must_include) else "FAIL"
        print(result)
        results.append([test.question, test.must_include, result, answer])

    table = pd.DataFrame(results, columns=["question", "must_include", "result", "answer"])
    table.to_csv("test_results.csv", index=False)

    passed = (table["result"] == "PASS").sum()
    print(f"\nPassed {passed} of {len(table)}")
    print("Tokens:", tokens["in"], "in,", tokens["out"], "out")
