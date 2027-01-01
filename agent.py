import anthropic
from dotenv import load_dotenv

from search import search_reviews
from tools import (
    daily_sales,
    find_sales_drops,
    get_bad_reviews,
    late_by_month,
    late_by_state,
    monthly_sales,
)

load_dotenv()
client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "monthly_sales",
        "description": "Get total orders and total sales for each month.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "daily_sales",
        "description": "Get total orders and sales for each day of one month. Use it to find unusual days.",
        "input_schema": {
            "type": "object",
            "properties": {
                "month": {
                    "type": "string",
                    "description": "First day of the month, like 2018-03-01",
                },
            },
            "required": ["month"],
        },
    },
    {
        "name": "find_sales_drops",
        "description": "Find the months where sales fell by more than 10%.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "late_by_month",
        "description": "Find the percentage of late orders for each month.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "late_by_state",
        "description": "Find the late order percentage and rank for each state with 100 or more orders in one month.",
        "input_schema": {
            "type": "object",
            "properties": {
                "month": {
                    "type": "string",
                    "description": "First day of the month, like 2018-03-01",
                },
            },
            "required": ["month"],
        },
    },
    {
        "name": "get_bad_reviews",
        "description": "Get 20 low-rated customer comments for one month and one state.",
        "input_schema": {
            "type": "object",
            "properties": {
                "month": {
                    "type": "string",
                    "description": "First day of the month, like 2018-03-01",
                },
                "state": {
                    "type": "string",
                    "description": "Two-letter state code, like RJ",
                },
            },
            "required": ["month", "state"],
        },
    },
    {
        "name": "search_reviews",
        "description": "Search all low-rated comments by meaning. Returns the 10 closest to a topic, for one month and one state.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "What to look for, in a few words, like postal strike",
                },
                "month": {
                    "type": "string",
                    "description": "First day of the month, like 2018-03-01",
                },
                "state": {
                    "type": "string",
                    "description": "Two-letter state code, like RJ",
                },
            },
            "required": ["topic", "month", "state"],
        },
    },
]

BUTTONS = {
    "monthly_sales": monthly_sales,
    "daily_sales": daily_sales,
    "find_sales_drops": find_sales_drops,
    "late_by_month": late_by_month,
    "late_by_state": late_by_state,
    "get_bad_reviews": get_bad_reviews,
    "search_reviews": search_reviews,
}

RULES = """You are a careful sales data analyst.
- Use only numbers from the tool results.
- Use late_rank to compare states. Rank 1 has the highest late percentage.
- Say how many comments support each complaint, like 3 of 20.
- search_reviews always returns 10 comments, even weak matches. Count only the ones that are really about the topic.
- Do not say something is the cause. Say it may be a reason.
- When sales fall, first check if the month before was unusually high. Use monthly_sales and daily_sales.
- All money is in Brazilian reais. Write it as R$, never $.
- Say "highest" or "lowest" only for the months you have checked, and name those months.
- Say "most" only when it is more than half.
- If the tools cannot answer the question, say so clearly. Do not guess.
- Keep the answer short and in simple English."""

tokens = {"in": 0, "out": 0}


def ask(question):
    """Answer one question by letting Claude use the tools."""
    messages = [{"role": "user", "content": question}]

    for step in range(10):
        reply = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=2000,
            system=RULES,
            tools=TOOLS,
            messages=messages,
        )
        tokens["in"] += reply.usage.input_tokens
        tokens["out"] += reply.usage.output_tokens
        messages.append({"role": "assistant", "content": reply.content})

        if reply.stop_reason != "tool_use":
            break

        results = []
        for block in reply.content:
            if block.type == "tool_use":
                print("Pressing button:", block.name, block.input)
                try:
                    content = BUTTONS[block.name](**block.input).to_string(index=False)
                except Exception as error:
                    content = "Error: " + str(error)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": content,
                })
        messages.append({"role": "user", "content": results})

    return "".join(block.text for block in reply.content if block.type == "text")


if __name__ == "__main__":
    question = input("Ask a question: ")
    answer = ask(question)
    print("\nANSWER:\n" + answer)

    choice = input("\nSave this report? (y/n): ")

    if choice.strip().lower() == "y":
        with open("report.md", "w", encoding="utf-8") as file:
            file.write(answer)
        print("Saved in report.md")
    else:
        print("Not saved")
