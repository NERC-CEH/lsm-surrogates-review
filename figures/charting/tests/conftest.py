"""Fixtures shared by the tests."""

from pathlib import Path

import pandas as pd
import pytest

TABLE = Path(__file__).parents[1] / "Table.csv"


@pytest.fixture(scope="module")
def raw() -> pd.DataFrame:
    return pd.read_csv(TABLE, dtype=str, keep_default_na=False)
