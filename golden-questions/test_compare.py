import pytest

from compare import same_rows


def test_order_and_extra_columns_are_ignored():
    assert same_rows([("Acme", 10), ("Birch", 5)], [["birch", 5.0, "x"], ["Acme", "10.00", "y"]])


def test_wrong_number_fails():
    assert not same_rows([("Acme", 10)], [["Acme", 11]])


def test_missing_and_extra_rows_fail():
    assert not same_rows([("Acme", 10), ("Birch", 5)], [["Acme", 10]])
    assert not same_rows([("Acme", 10)], [["Acme", 10], ["Birch", 5]])


def test_empty_trusted_answer_is_an_error():
    with pytest.raises(ValueError):
        same_rows([], [])
