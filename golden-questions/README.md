# Golden questions: test an AI that answers questions about your data

A question, a query you trust, and a test that compares the rows. Use it with [FactQL](https://factql.ai/?ref=gh-golden) or any other tool: the thing under test is one function that takes a question and returns rows.

The data is the made-up set in [`../ai-cost-per-customer/data`](../ai-cost-per-customer/data).

| File | What it is |
|---|---|
| `golden.yaml` | four questions, each with a query that gives the right answer |
| `compare.py` | compares rows: ignores order and extra columns, allows a cent of rounding |
| `answerers.py` | what is being tested. `broken` stands in for an agent that writes believable, wrong queries |
| `test_golden.py`, `test_compare.py` | the tests |
| `golden.yml` | a GitHub Actions workflow to copy into `.github/workflows/` |

## Run it

```bash
pip install -r requirements.txt
pytest                     # no account needed: 2 of 8 tests should FAIL, on purpose
```

Then test real answers. Load the four CSV files into FactQL first (`python ask.py` in `../ai-cost-per-customer` does it), and:

```bash
export FACTQL_API_KEY="fl_live_..."   # from https://factql.ai/signup/?ref=gh-golden
ANSWERER=factql pytest
```

Each full run asks four questions, and they count towards your plan.

To test your own tool, add a function to `answerers.py` that takes a question and returns a list of rows.

Docs: https://docs.factql.ai/?ref=gh-golden
