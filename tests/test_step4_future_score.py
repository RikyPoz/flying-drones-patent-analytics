"""Step 4: precision at k, prudent top-3 firm score, CPC areas, year roles (toy data)."""
import numpy as np
import pandas as pd
import pytest

from tests.notebook_functions import load

NB = "Step4/1-FutureScore.ipynb"


def test_at_k():
    f = load(NB, "at_k", K=2)
    precision, recall = f.at_k([1, 0, 1, 0, 0], [0.9, 0.8, 0.7, 0.1, 0.2])
    assert precision == pytest.approx(0.5)   # top 2 by score: one hit
    assert recall == pytest.approx(0.5)      # one of the two hits found


def prudent(seed=0):
    return load(NB, "prudent_top3", rng_agg=np.random.default_rng(seed)).prudent_top3


class NoResampling:
    """Stand-in for the random generator: every 'resample' is the portfolio itself."""
    def choice(self, values, n):
        return values


def test_prudent_top3_is_mean_of_three_best():
    f = load(NB, "prudent_top3", rng_agg=NoResampling())
    assert f.prudent_top3(pd.Series([0.1, 0.2, 0.3, 0.6, 0.9])) == pytest.approx((0.3 + 0.6 + 0.9) / 3)


def test_prudent_top3_constant_portfolio():
    assert prudent()(pd.Series([0.4] * 6)) == pytest.approx(0.4)


def test_prudent_top3_is_not_carried_by_one_patent():
    s = pd.Series([0.9] + [0.1] * 9)
    plain_top3 = s.nlargest(3).mean()                  # 0.367
    value = prudent()(s)
    assert value < plain_top3
    assert value == pytest.approx(0.1)                 # 0.9 is missing from ~35% of resamples > 10th percentile


def test_prudent_top3_reproducible_with_seed():
    s = pd.Series([0.2, 0.5, 0.3, 0.8, 0.1, 0.6])
    assert prudent(0)(s) == prudent(0)(s)
    assert s.min() <= prudent(0)(s) <= s.nlargest(3).mean()


def test_combine_mean_treats_missing_as_zero():
    f = load(NB, "combine_mean")
    table = pd.DataFrame({"x": [1.0, 3.0], "y": [2.0, np.nan]})
    assert f.combine_mean(table, {"x": 1, "y": 1}).tolist() == pytest.approx([75, 75])


def test_in_area_subclass_prefix_and_exact_main_group():
    f4 = load(NB, "in_area")
    f6 = load("Step6/1-Overlap.ipynb", "in_area")
    groups = pd.Series(["G05D1", "G05D10", "G06N3", "B64C", "H04W4"])
    expected = [True, False, True, False, False]       # G05D1 exact (not G05D10); G06N subclass prefix
    assert f4.in_area(groups, ["G05D1", "G06N"]).tolist() == expected
    assert f6.in_area(groups, ["G05D1", "G06N"]).tolist() == expected   # Steps 4 and 6 agree


def test_role_of_year():
    f = load(NB, "role_of_year", TRAIN_YEARS=(2008, 2015), TEST_YEARS=(2016, 2019), NEW_YEARS=(2020, 2022))
    assert [f.role_of_year(y) for y in (2007, 2008, 2015, 2016, 2019, 2020, 2022, 2023)] == \
        ["history", "train", "train", "test", "test", "newest", "newest", "history"]
