import csv
import itertools
import functools
from typing import Dict, Iterable, Iterator, Tuple

CSV_PATH = "data/sales.csv"

def read_sales_rows(path: str = CSV_PATH) -> Iterator[Dict[str, str]]:
    """
    Stream rows from the CSV file as dictionaries.
    All values (including Price) are strings as read from CSV.
    """
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row

def convert_price(row: Dict[str, str]) -> Dict[str, object]:
    """
    Query 0 (shared transformation) – demonstrates `map`:
    Convert Price from string to float in a streaming fashion.
    This is used as the first step of every analytical pipeline.
    """
    # Make a shallow copy so the original row is not mutated upstream.
    new_row = dict(row)
    new_row["Price"] = float(row["Price"])
    return new_row


# ---------------------------------------------------------------------
# Query 1: Transformation and Filtering (map + filter)
# Task: Identify all 'Electronics' transactions and compute 7% tax.
# Output: list of tuples: (TransactionID, Taxed_Price)
# ---------------------------------------------------------------------
def get_taxed_electronic_price(
    rows: Iterable[Dict[str, object]]
) -> Iterable[Tuple[str, float]]:
    """
    Demonstrates:
      - map: shared convert_price() already used before this function.
      - filter: select only 'Electronics' category.
      - map: transform to (TransactionID, Taxed_Price) tuples.
    """
    # Filter to only Electronics
    electronics_rows = filter(
        lambda r: r["Category"] == "Electronics", rows
    )

    # Apply the 7% tax and shape the output
    taxed_prices = map(
        lambda r: (r["TransactionID"], round(r["Price"] * 1.07, 2)),
        electronics_rows,
    )

    return taxed_prices


# ---------------------------------------------------------------------
# Query 2: Simple Aggregation (sum / reduce)
# Task: Total revenue (sum of all prices) for the entire dataset.
# Output: single number (total revenue)
# ---------------------------------------------------------------------
def get_total_revenue(rows: Iterable[Dict[str, object]]) -> float:
    """
    Demonstrates:
      - functools.reduce: accumulate sum of Price over all rows.
    """
    def reducer(acc, row):
        return acc + row["Price"]

    return functools.reduce(reducer, rows, 0.0)


# ---------------------------------------------------------------------
# Query 3: Complex Reduction (functools.reduce)
# Task: Find the single most expensive transaction (ID, Price).
# Output: tuple: (Max_TransactionID, Max_Price)
# ---------------------------------------------------------------------
def get_most_expensive_transaction(
    rows: Iterable[Dict[str, object]]
) -> Tuple[str, float]:
    """
    Demonstrates:
      - functools.reduce to perform a custom reduction that keeps track
        of the row with the maximum Price.
    """

    def reducer(
        current_max: Dict[str, object] | None, row: Dict[str, object]
    ) -> Dict[str, object]:
        if current_max is None or row["Price"] > current_max["Price"]:
            return row
        return current_max

    max_row = functools.reduce(reducer, rows, None)

    if max_row is None:
        raise ValueError("No rows available to determine maximum transaction.")

    return max_row["TransactionID"], max_row["Price"]


# ---------------------------------------------------------------------
# Query 4: Grouping and Aggregation (sorted + itertools.groupby)
# Task: Total revenue per Category.
# Output: list of tuples: [(Category, Total_Revenue), ...]
# ---------------------------------------------------------------------
def get_category_revenue(
    rows: Iterable[Dict[str, object]]
) -> Iterable[Tuple[str, float]]:
    """
    Demonstrates:
      - sorted: prerequisite for itertools.groupby; ensures all rows of
        a given category are contiguous.
      - itertools.groupby: group rows by their Category.
      - sum: aggregation per group.
    """
    # Materialize minimally to sort (required for groupby)
    sorted_rows = sorted(rows, key=lambda r: r["Category"])

    # groupby requires the same key function used for sorting
    grouped = itertools.groupby(sorted_rows, key=lambda r: r["Category"])

    # For each category, sum the prices in its group
    category_totals = map(
        lambda cg: (cg[0], sum(row["Price"] for row in cg[1])),
        grouped,
    )

    return category_totals


# ---------------------------------------------------------------------
# Query 5: Combined Operations (map, filter, reduce in a chain)
# Task: Average price of all transactions that cost < 100.
# Output: single number (average price)
# ---------------------------------------------------------------------
def get_average_price_under_100(rows: Iterable[Dict[str, object]]) -> float:
    """
    Demonstrates:
      - map: project rows -> their Price values.
      - filter: keep only prices < 100.
      - functools.reduce: compute (sum, count) in one pass.
    """

    # Map rows to just their price values
    prices_stream = map(lambda r: r["Price"], rows)

    # Filter prices less than 100
    filtered_prices = filter(lambda p: p < 100, prices_stream)

    # Reduce to (sum, count)
    def reducer(
        acc: Tuple[float, int], price: float
    ) -> Tuple[float, int]:
        total, count = acc
        return total + price, count + 1

    total, count = functools.reduce(reducer, filtered_prices, (0.0, 0))

    if count == 0:
        return 0.0

    return total / count

def main() -> None:

    # Query 1: Electronics with 7% tax
    rows_q1 = map(convert_price, read_sales_rows())
    taxed_electronics = list(get_taxed_electronic_price(rows_q1))

    # Query 2: Total revenue across all transactions
    rows_q2 = map(convert_price, read_sales_rows())
    total_revenue = get_total_revenue(rows_q2)

    # Query 3: Most expensive transaction
    rows_q3 = map(convert_price, read_sales_rows())
    max_tx_id, max_price = get_most_expensive_transaction(rows_q3)

    # Query 4: Revenue per category
    rows_q4 = map(convert_price, read_sales_rows())
    revenue_per_category = list(get_category_revenue(rows_q4))

    # Query 5: Average price of transactions under 100
    rows_q5 = map(convert_price, read_sales_rows())
    avg_under_100 = get_average_price_under_100(rows_q5)

    # -----------------------------------------------------------------
    # Output
    # -----------------------------------------------------------------
    print("=== Query 1: Electronics transactions with 7% tax ===")
    print("Format: (TransactionID, Taxed_Price)")
    print(f"{taxed_electronics}\n")

    print("=== Query 2: Total revenue (all transactions) ===")
    print(f"${total_revenue:,.2f}\n")

    print("=== Query 3: Most expensive transaction (ID, Price) ===")
    print(f"{(max_tx_id, max_price)}")

    print("=== Query 4: Revenue per category ===")
    print(f"{dict(revenue_per_category)}\n")

    print("=== Query 5: Average price of transactions under 100 ===")
    print(f"{avg_under_100:.2f}")


if __name__ == "__main__":
    main()