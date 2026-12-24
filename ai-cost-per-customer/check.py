"""Work out the answer yourself, on your own machine. No account needed."""
import duckdb

if __name__ == "__main__":
    print(duckdb.sql(open("margin.sql").read()))
