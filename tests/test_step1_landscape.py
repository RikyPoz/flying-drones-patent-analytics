"""Step 1: growth rate, fractional counting, fading classes (toy data, answers worked out by hand)."""
import numpy as np
import pandas as pd
import pytest

from tests.notebook_functions import load

S1 = load("Step1/1-GeneralDescription.ipynb", "cagr", "_split_equally")


def test_cagr_known_value():
    # 100 -> 121 in two years = +10% a year
    assert S1.cagr(pd.Series({2010: 100, 2011: 110, 2012: 121}), 2010, 2012) == pytest.approx(0.10)


def test_cagr_undefined_cases_are_nan():
    s = pd.Series({2010: 0, 2012: 50, 2014: 0})
    assert np.isnan(S1.cagr(s, 2010, 2012))       # zero at the start
    assert np.isnan(S1.cagr(s, 2012, 2014))       # zero at the end
    assert np.isnan(S1.cagr(s, 2011, 2012))       # year missing


def test_split_equally_gives_each_family_a_total_of_one():
    pairs = pd.DataFrame({
        "unit_id": [1, 1, 1, 2, 3],
        "year":    [2020, 2020, 2020, 2020, 2021],
        "ctry":    ["IT", "FR", "IT", "IT", "DE"],   # family 1 listed twice for IT: counted once
    })
    out = S1._split_equally(pairs, "ctry").set_index(["ctry", "year"])["n_frac"]
    assert out[("IT", 2020)] == pytest.approx(1.5)   # half of family 1 + all of family 2
    assert out[("FR", 2020)] == pytest.approx(0.5)
    assert out[("DE", 2021)] == pytest.approx(1.0)
    assert out.sum() == pytest.approx(3)             # three families in total


def fading(cpc_rows, min_families=1):
    cpc = pd.DataFrame(cpc_rows, columns=["docdb_family_id", "subclass", "year"])
    year = cpc.drop_duplicates("docdb_family_id").set_index("docdb_family_id")["year"]
    return load("Step1/1b-FadingAndSecrecy.ipynb", "fractional", "fading_table",
                cpc=cpc[["docdb_family_id", "subclass"]], YEAR=year,
                P1=(2013, 2017), P2=(2018, 2022), MIN_FAMILIES=min_families)


def test_fractional_splits_multi_class_families():
    f = fading([(1, "X", 2014), (1, "Y", 2014), (2, "X", 2019), (3, "X", 2010)])   # family 3 is outside both periods
    t = f.fractional("subclass")
    assert t.loc["X", "p1"] == pytest.approx(0.5) and t.loc["Y", "p1"] == pytest.approx(0.5)
    assert t.loc["X", "p2"] == pytest.approx(1.0)
    assert t.values.sum() == pytest.approx(2)


def test_fading_table_status_against_sector_growth():
    # Period 1: X 2, Y 2, L 2 families (6). Period 2: X 6, Y 1, L 3 (10). Sector growth = 10/6 - 1 = +66.7%.
    rows, fam = [], 0
    for cls, n1, n2 in [("X", 2, 6), ("Y", 2, 1), ("L", 2, 3)]:
        for year, n in [(2015, n1), (2020, n2)]:
            for _ in range(n):
                fam += 1
                rows.append((fam, cls, year))
    rows.append((999, "Z", 2020))                   # new in period 2 only: below MIN_FAMILIES, not judged
    out, sector_growth = fading(rows, min_families=2).fading_table("subclass")
    assert sector_growth == pytest.approx(11 / 6 - 1)      # 11 families in period 2 with Z
    assert list(out.index) == ["Y", "L", "X"]               # sorted by growth relative to the sector
    assert dict(out["status"]) == {"Y": "declining", "L": "losing ground", "X": "gaining"}
    assert out.loc["X", "growth %"] == pytest.approx(200.0)
    assert out.loc["L", "growth %"] == pytest.approx(50.0)
    assert out.loc["X", "share change (pp)"] == pytest.approx(round(100 * (6 / 11 - 2 / 6), 2))
    assert "Z" not in out.index
