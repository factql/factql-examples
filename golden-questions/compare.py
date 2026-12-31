"""Compare two sets of rows the way a careful person would."""
from decimal import Decimal


def _clean(value):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (int, float, Decimal)):
        return float(value)
    text = str(value).strip()
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return text.lower()


def _same(a, b, tolerance):
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= tolerance
    return a == b


def _row_matches(expected, actual, tolerance):
    """Every expected value appears in the row. Extra columns are allowed."""
    left = list(actual)
    for want in expected:
        hit = next((i for i, got in enumerate(left) if _same(want, got, tolerance)), None)
        if hit is None:
            return False
        left.pop(hit)
    return True


def same_rows(expected, actual, tolerance=0.01):
    """Same number of rows, each expected row found once. Order is ignored."""
    expected = [[_clean(v) for v in row] for row in expected]
    actual = [[_clean(v) for v in row] for row in actual]
    if not expected:
        raise ValueError("The trusted query returned no rows, so this case proves nothing.")
    if len(expected) != len(actual):
        return False
    left = list(actual)
    for want in expected:
        hit = next((i for i, got in enumerate(left) if _row_matches(want, got, tolerance)), None)
        if hit is None:
            return False
        left.pop(hit)
    return True
