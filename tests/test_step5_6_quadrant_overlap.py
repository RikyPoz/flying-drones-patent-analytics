"""Step 5 quadrant boxes and Step 6 overlap helpers: CPC main groups, technical codes, RTA (toy data)."""
import pandas as pd
import pytest

from tests.notebook_functions import load

Q = load("Step5/1-MagicQuadrant.ipynb", "box")


@pytest.mark.parametrize("future, present, expected", [
    (110, 80, "Leaders"),        # high future, high present
    (110, 60, "Visionaries"),    # high future, low present
    (90, 80, "Challengers"),     # low future, high present
    (90, 60, "Niche players"),   # low future, low present
    (100, 80, "Challengers"),    # on the future line counts as below it
    (110, 70, "Visionaries"),    # on the present median counts as below it
])
def test_quadrant_box(future, present, expected):
    assert Q.box(future, present, 100, 70) == expected


NB6 = "Step6/1-Overlap.ipynb"


def test_main_group():
    f = load(NB6, "main_group")
    assert f.main_group(pd.Series(["B64U 10/13", "G05D1/10", "B64C39/024"])).tolist() == ["B64U10", "G05D1", "B64C39"]


def test_keep_group_drops_indexing_codes():
    groups = pd.Series(["B64U10", "B64U2101", "G05D1"])
    assert load(NB6, "keep_group", TECH_ONLY=True).keep_group(groups).tolist() == [True, False, True]
    assert load(NB6, "keep_group", TECH_ONLY=False).keep_group(groups).tolist() == [True, True, True]


def test_rta_table():
    f = load(NB6, "rta_table")
    fs = pd.DataFrame({"docdb_family_id": [1, 2, 3, 4], "subclass": ["B64U", "B64U", "G05D", "G06N"]})
    out = f.rta_table(fs, [1, 3])
    # Firm: 1 of 2 families in B64U (sector 2 of 4) -> RTA 1; 1 of 2 in G05D (sector 1 of 4) -> RTA 2
    assert out["RTA"].to_dict() == {"G05D": 2.0, "B64U": 1.0}
    assert list(out.index) == ["G05D", "B64U"]
    assert f.rta_table(fs, []).empty
