"""Check utils.py's field types against Table.csv and the codebook."""

from pathlib import Path

import re

from figures import utils

HERE = Path(__file__).parent
TABLE = HERE.parent / "Table.csv"
CODEBOOK = HERE.parents[2] / "charting" / "codebook.md"

TYPE_SETS = {
    "scalar": utils.SCALAR_FIELDS,
    "list": utils.LIST_FIELDS,
    "boolean": utils.BOOLEAN_FIELDS,
    "integer": utils.INTEGER_FIELDS,
}


def test_every_column_has_one_type(raw):
    for col in raw.columns:
        types = [t for t, fields in TYPE_SETS.items() if col in fields]
        assert len(types) == 1, f"{col!r} is typed {types or 'nowhere'} in utils.py"


def test_codebook_types_match_utils(raw):
    """Every field typed in codebook.md has that type in utils.py."""
    typed = re.findall(
        r"^\| `(\w+)` \| (scalar|list|boolean|integer) \|", CODEBOOK.read_text(), re.M
    )
    assert typed, "no typed fields found in codebook.md"
    for col, shape in typed:
        if col in raw.columns:
            assert col in TYPE_SETS[shape], f"{col!r} is a {shape} in codebook.md"


def test_load_corpus_parses_every_row(raw):
    df = utils.load_corpus(TABLE)
    assert list(df["name"]) == list(raw["name"])
