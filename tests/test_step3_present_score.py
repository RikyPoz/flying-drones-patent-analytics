"""Step 3: forward citations, cohort normalisation, weighted mean vs RRF score (toy data)."""
import math

import numpy as np
import pandas as pd
import pytest

from tests.notebook_functions import load

NB = "Step3/1-PresentValueScore.ipynb"


def test_forward_citations_window_and_completeness():
    families_window = pd.DataFrame({"docdb_family_id": [1, 2, 3], "first_publn_year": [2018, 2023, 2019]})
    fcit = pd.DataFrame({
        "cited_family":  [1, 1, 1, 1, 1, 2],
        "citing_family": [10, 11, 12, 10, 13, 14],
        "lag":           [1, 3, 4, 2, 2, 1],
        "citing_year":   [2019, 2021, 2022, 2020, 2026, 2024],
    })
    f = load(NB, "forward_citations", fcit=fcit, families_window=families_window, LAST_YEAR=2025)
    fwd = f.forward_citations(3)
    # Family 1: citing 10 (twice, counted once) and 11; 12 is outside the window, 13 after LAST_YEAR
    assert fwd.iloc[0] == 2
    assert math.isnan(fwd.iloc[1])   # 2023 + 3 > 2025: window not complete yet
    assert fwd.iloc[2] == 0          # complete window, no citations


def test_normalise_by_cohort():
    families_window = pd.DataFrame({"priority_year": [2010, 2010, 2010, 2011, 2011]})
    f = load(NB, "normalise_by_cohort", families_window=families_window, COHORT=["priority_year"])
    out = f.normalise_by_cohort(pd.Series([2.0, 4.0, np.nan, 0.0, 0.0]))
    assert out.iloc[0] == pytest.approx(2 / 3) and out.iloc[1] == pytest.approx(4 / 3)   # cohort mean 3
    assert math.isnan(out.iloc[2])                                                       # missing stays missing
    assert out.iloc[3] == 0 and out.iloc[4] == 0                                         # zero-mean cohort


@pytest.fixture
def score():
    return load(NB, "combine", "final_rank", RRF_C=3)


TABLE = pd.DataFrame({"x": [1.0, 2.0, 3.0], "y": [3.0, 3.0, 3.0]}, index=["a", "b", "c"])


def test_combine_weighted_mean(score):
    out = score.combine(TABLE, {"x": 1, "y": 1}, "mean")
    assert out.tolist() == pytest.approx([75, 100, 125])     # 100 x (0.5 x value/mean + 0.5 x 1)


def test_combine_rrf(score):
    out = score.combine(TABLE, {"x": 1, "y": 1}, "rrf")
    # rank on x: c 1, b 2, a 3; all tied first on y. 100 x sum w (C+1)/(C+rank), C = 3
    assert out.tolist() == pytest.approx([100 * (0.5 * 4 / 6 + 0.5), 100 * (0.5 * 4 / 5 + 0.5), 100])


def test_combine_rejects_bad_input(score):
    with pytest.raises(ValueError):
        score.combine(TABLE, {"x": -1, "y": 2}, "mean")
    with pytest.raises(ValueError):
        score.combine(TABLE.assign(x=[1.0, np.nan, 3.0]), {"x": 1, "y": 1}, "rrf")
    with pytest.raises(ValueError):
        score.combine(TABLE.assign(y=0.0), {"x": 1, "y": 1}, "mean")
    with pytest.raises(ValueError):
        score.combine(TABLE, {"x": 1, "y": 1}, "median")


def test_final_rank_ties(score):
    assert score.final_rank(pd.Series([90.0, 100.0, 90.0])).tolist() == [2, 1, 2]
