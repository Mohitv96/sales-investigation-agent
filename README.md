# Sales Investigation Agent

An AI agent that investigates **why** sales fell or deliveries got worse. You ask a question in English. The agent decides which data to check, runs SQL, searches customer reviews by meaning, and writes a short report. Nothing is saved until a person approves it.

**Built with:** PostgreSQL, SQL, Python, Claude (Haiku 5.5), sentence-transformers

## Example

**Question:** Why did sales fall in December 2017?

**What the agent did:** checked monthly sales, then daily sales for November, then daily sales for December.

**What it found:** December sales were 26.5% below November, but November was unusually high. 24 November had 1,147 orders, a date that matches Black Friday. December was still 12% above October.

## How it works

```
Question
  -> Claude picks a tool
  -> Python runs the SQL or the review search
  -> Claude reads the result, then picks another tool or answers
  -> A person approves the report (y/n)
```

| Tool | What it finds |
|---|---|
| `monthly_sales` | Orders and sales for each month |
| `daily_sales` | Orders and sales for each day of a month |
| `find_sales_drops` | Months where sales fell by more than 10% |
| `late_by_month` | Late delivery percentage for each month |
| `late_by_state` | Late delivery percentage and rank for each state |
| `get_bad_reviews` | 20 low-rated comments for a month and state |
| `search_reviews` | The 10 low-rated comments closest in meaning to a topic (RAG) |

The reviews are in Portuguese. A multilingual embedding model lets an English question find Portuguese comments.

## Key findings

- **March 2018 had the worst deliveries:** 21.4% of orders arrived late.
- **Rio de Janeiro had the highest late rate among states with 500 or more orders that month:** 36.9% (319 of 864).
- **Late orders get lower ratings:** 2.55 stars on average, against 4.28 for on-time orders.

## Safety and testing

- The agent uses a **read-only** database login, so it cannot change data.
- SQL does the calculations. Claude explains them.
- The agent passed **20 of 20** questions in `test_questions.csv` (one run, January 2027). The answers are in `test_results.csv`.
- An early version said one state was worse than another when it was not. Ranking the states in SQL fixed it, and that question is now a test.

**Limits:** the tests check key numbers and words, not every sentence. The test set is small, and Claude's answers can vary between runs, so a person should still review each report.

## Run it yourself

1. Create a PostgreSQL database named `olist`.
2. Put the Olist CSV files in a folder named `data`.
3. Create a file named `.env`:

   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=olist
   DB_USER=your_user
   DB_PASSWORD=your_password
   READER_USER=agent_reader
   READER_PASSWORD=choose_a_password
   ANTHROPIC_API_KEY=your_key
   ```

4. Install the packages and load the data:

   ```bash
   pip install -r requirements.txt
   python load_data.py
   ```

5. Run `create_reader.sql` in the `olist` database, with your own password.
6. Prepare the review search, then start the agent:

   ```bash
   python build_index.py
   python agent.py
   ```

To run the tests, use `python run_tests.py`. This uses API credit.

## Files

| File | What it does |
|---|---|
| `schema.sql` | Creates the 7 tables |
| `load_data.py` | Loads the CSV files |
| `create_reader.sql` | Creates the read-only login |
| `analysis.sql` | The SQL analysis behind the tools |
| `db.py` | Runs read-only queries |
| `tools.py` | The SQL tools |
| `build_index.py`, `search.py` | Prepare and run the review search |
| `agent.py` | The agent |
| `run_tests.py` | Tests the agent |

## How it was built

I built this with Claude's help for the code and test design.

## Data

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed CC BY-NC-SA 4.0. It has about 100,000 real, anonymised orders from 2016 to 2018. The data is not included here. This project used the copy at [dujiaying/olist](https://github.com/dujiaying/olist), which has 100,000 review rows, so other versions may give slightly different review numbers.
