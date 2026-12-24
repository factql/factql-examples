"""Upload the four CSVs to FactQL, ask in plain English, compare with margin.sql."""
import pathlib
import time

import duckdb
from factql import FactQL
import httpx

API = "https://api.factql.ai"
QUESTION = (
    "Which customers cost us more in AI usage than they paid us, net of refunds, "
    "in December 2026? Price each day's tokens at the rate valid on that day. "
    "Show customer name, AI cost and net paid."
)


def upload(client, files):
    """Send each CSV, then wait until FactQL has read all the tables."""
    me = client.whoami()
    base = f"{API}/clients/{me['client_id']}"
    ws = me["workspace_id"]
    headers = {"X-API-Key": client.api_key}
    for path in files:
        r = httpx.post(
            f"{base}/workspaces/{ws}/files",
            headers=headers,
            files={"file": (path.name, path.read_bytes(), "text/csv")},
            timeout=120,
        )
        r.raise_for_status()
        print("uploaded", path.name)

    status = {}
    for _ in range(60):  # up to 10 minutes
        r = httpx.get(
            f"{base}/schema/status", headers=headers, params={"workspace_id": ws}, timeout=30
        )
        r.raise_for_status()
        status = r.json()
        if status["status"] == "failed":
            break
        if status["status"] == "ready" and status["table_count"] >= len(files):
            return
        time.sleep(10)
    raise SystemExit(f"Tables not ready: {status}")


def matches(answer, expected):
    """Same customers, and each one's AI cost and net paid appear in its row."""
    if len(answer.rows) != len(expected):
        return False
    for name, ai_cost, net_paid, _margin in expected:
        row = next((r for r in answer.rows if name in r), None)
        if row is None:
            return False
        numbers = []
        for value in row:
            try:
                numbers.append(float(value))
            except (TypeError, ValueError):
                pass
        for want in (ai_cost, net_paid):
            if not any(abs(n - float(want)) < 0.01 for n in numbers):
                return False
    return True


def main():
    client = FactQL()  # reads FACTQL_API_KEY
    upload(client, sorted(pathlib.Path("data").glob("*.csv")))

    answer = client.ask(QUESTION)
    print("\n" + (answer.text or ""))
    print("\nThe query that ran:\n" + (answer.sql or "(none)"))
    print("\nThe rows:", answer.columns)
    for row in answer.rows:
        print(row)

    expected = duckdb.sql(open("margin.sql").read()).fetchall()
    print("\nMatches margin.sql:", matches(answer, expected))


if __name__ == "__main__":
    main()
