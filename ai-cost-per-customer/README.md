# Which customers cost more in AI than they pay?

Four small CSV files, one question, two ways to answer it: your own query, and a plain-English question to [FactQL](https://factql.ai/?ref=github). The second is checked against the first.

All data here is made up.

| File | One row is |
|---|---|
| `data/ai_daily_usage.csv` | one customer, one day, one model size: requests and tokens |
| `data/ai_prices.csv` | a price per million tokens, with the dates it applied |
| `data/customer_payments.csv` | a payment, or a refund as a negative amount |
| `data/customers.csv` | a customer |

## Run it

```bash
pip install -r requirements.txt
python check.py                      # your own query, on your machine, no account
export FACTQL_API_KEY="fl_live_..."  # from https://factql.ai/signup/?ref=github
python ask.py                        # upload, ask, compare
```

Use a full-access key on your own machine or server (`ask.py` uploads files, which an ask-only key can't do), and an empty workspace.

`check.py` should print:

| customer_name | ai_cost_usd | net_paid_usd | margin_usd |
|---|---|---|---|
| Northwind Travel | 1593.92 | 1200 | -393.92 |
| Lumen Studio | 200.26 | 150 | -50.26 |

Docs: https://docs.factql.ai
