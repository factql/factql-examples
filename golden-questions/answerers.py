"""The thing under test: a function that takes a question and returns rows."""
import os
import pathlib

import duckdb

DATA = pathlib.Path(__file__).parents[1] / "ai-cost-per-customer" / "data"


def local_db():
    db = duckdb.connect()
    for path in sorted(DATA.glob("*.csv")):
        db.sql(f"CREATE TABLE {path.stem} AS SELECT * FROM read_csv('{path}')")
    return db


def broken(question):
    """Stands in for an agent that writes a believable but wrong query."""
    db = local_db()
    if "cost us more" in question:
        # The classic mistake: every payment repeats once per usage row.
        return db.sql("""
            SELECT c.customer_name, SUM(u.tokens / 1e6 * p.usd_per_million_tokens) AS cost,
                   SUM(y.amount_usd) AS paid
            FROM ai_daily_usage u
            JOIN ai_prices p ON p.model_size = u.model_size
             AND u.usage_date BETWEEN p.valid_from AND p.valid_to
            JOIN customer_payments y USING (customer_id)
            JOIN customers c USING (customer_id)
            GROUP BY 1 HAVING cost > paid""").fetchall()
    if "net of refunds" in question:
        return db.sql("SELECT SUM(amount_usd) FROM customer_payments WHERE amount_usd > 0").fetchall()
    if "How many" in question:
        return db.sql("SELECT COUNT(DISTINCT customer_id) FROM ai_daily_usage").fetchall()
    return db.sql("""
        SELECT customer_name, SUM(tokens) FROM ai_daily_usage JOIN customers USING (customer_id)
        GROUP BY 1 ORDER BY 2 DESC LIMIT 3""").fetchall()


def factql(question):
    from factql import FactQL
    return FactQL().ask(question).rows  # reads FACTQL_API_KEY


ANSWERERS = {"broken": broken, "factql": factql}
answer = ANSWERERS[os.environ.get("ANSWERER", "broken")]
