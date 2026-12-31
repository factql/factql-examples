import pathlib

import pytest
import yaml

from answerers import answer, local_db
from compare import same_rows

CASES = yaml.safe_load((pathlib.Path(__file__).parent / "golden.yaml").read_text())


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_golden(case):
    expected = local_db().sql(case["sql"]).fetchall()
    actual = answer(case["question"])
    assert same_rows(expected, actual), f"\nexpected: {expected}\ngot:      {actual}"
