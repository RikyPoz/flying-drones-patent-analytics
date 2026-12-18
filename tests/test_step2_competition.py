"""Step 2: concentration (HHI, CR4/CR8, Gini), entry and fastest-growing subfields (toy data)."""
import math

import numpy as np
import pandas as pd
import pytest

from Step2.competition import applicants_and_entry, concentration
from Step2.subfields import subfield_growth


def links_from(portfolios, year=2020):
    """{applicant: number of families} -> one row per (family, applicant)."""
    rows, fam = [], 0
    for applicant, n in portfolios.items():
        for _ in range(n):
            fam += 1
            rows.append({"unit_id": fam, "applicant": applicant, "year": year})
    return pd.DataFrame(rows)


def test_concentration_known_shares():
    # Shares 0.6 / 0.3 / 0.1
    overall, _ = concentration(links_from({"A": 6, "B": 3, "C": 1}), 2020, 2020)
    r = overall.iloc[0]
    assert r["hhi"] == pytest.approx(0.36 + 0.09 + 0.01)
    assert r["numbers_equivalent"] == pytest.approx(1 / 0.46)
    assert r["cr4_pct"] == pytest.approx(100) and r["cr8_pct"] == pytest.approx(100)
    assert r["gini"] == pytest.approx(1 / 3)                 # sum|xi-xj| / (2 n^2 mean) for 1, 3, 6
    assert r["cv"] == pytest.approx(np.std([6, 3, 1], ddof=1) / np.mean([6, 3, 1]))
    assert r["applicants"] == 3 and r["linked_families"] == 10


def test_concentration_extremes():
    equal, _ = concentration(links_from({a: 4 for a in "ABCDE"}), 2020, 2020)
    assert equal.iloc[0]["hhi"] == pytest.approx(0.2)
    assert equal.iloc[0]["numbers_equivalent"] == pytest.approx(5)
    assert equal.iloc[0]["gini"] == pytest.approx(0)
    assert equal.iloc[0]["cr4_pct"] == pytest.approx(80)
    monopoly, _ = concentration(links_from({"A": 7}), 2020, 2020)
    assert monopoly.iloc[0]["hhi"] == pytest.approx(1)


def test_shared_family_counts_once_per_applicant():
    links = pd.DataFrame({"unit_id": [1, 1, 2], "applicant": ["A", "B", "A"], "year": 2020})
    overall, _ = concentration(links, 2020, 2020)
    assert overall.iloc[0]["family_applicant_credits"] == 3
    assert overall.iloc[0]["linked_families"] == 2
    assert overall.iloc[0]["hhi"] == pytest.approx((2 / 3) ** 2 + (1 / 3) ** 2)


def test_concentration_windows():
    links = pd.concat([links_from({"A": 1}, year=y) for y in range(2000, 2007)])
    _, windows = concentration(links, 2000, 2006, window=3)
    assert list(zip(windows["period_start"], windows["period_end"])) == [(2000, 2002), (2003, 2005), (2006, 2006)]
    assert list(windows["full_window"]) == [True, True, False]
    with pytest.raises(ValueError):
        concentration(links, 2000, 2006, window=0)


def entry_toy():
    links = pd.DataFrame({
        "unit_id":   [1, 2, 3, 4],
        "applicant": ["A", "A", "B", "B"],
        "year":      [2010, 2016, 2016, 2017],
    })
    links["name"], links["type"], links["ctry"] = links["applicant"], "firm", "IT"
    first_ever = pd.Series({"A": 2005, "B": 2016})
    return applicants_and_entry(links, first_ever, 2010, 2018, 2017, split_year=2015)


def test_applicants_incumbent_vs_entrant():
    ranked, _ = entry_toy()
    r = ranked.set_index("applicant")
    assert list(ranked["applicant"]) == ["A", "B"]           # tie on families: alphabetical
    assert r.loc["A", "status"] == "incumbent" and r.loc["B", "status"] == "entrant"
    assert r.loc["A", "families_since_split"] == 1 and r.loc["B", "families_since_split"] == 2
    assert (r.loc["A", "first_sector_year"], r.loc["A", "last_sector_year"]) == (2010, 2016)


def test_annual_entry_and_disappearance():
    _, annual = entry_toy()
    a = annual.set_index("year")
    assert a.loc[2010, "active_applicants"] == 1 and a.loc[2010, "new_to_sector"] == 1
    assert a.loc[2016, "active_applicants"] == 2 and a.loc[2016, "new_to_sector"] == 1   # B enters
    assert a.loc[2016, "new_to_patenting"] == 1          # B's first patent ever; A started in 2005
    assert a.loc[2010, "new_to_patenting"] == 0
    assert a.loc[2016, "entrant_family_share_pct"] == pytest.approx(50)
    assert a.loc[2016, "last_observed"] == 1 and a.loc[2017, "last_observed"] == 1
    assert a.loc[2010, "disappearance_pct"] == pytest.approx(0)
    assert math.isnan(a.loc[2016, "disappearance_pct"])  # needs 3 complete years after it
    assert a.loc[2011, "active_applicants"] == 0          # empty years are kept
    assert bool(a.loc[2018, "incomplete_year"]) and not bool(a.loc[2017, "incomplete_year"])


def test_subfield_growth_windows_and_generic_codes():
    rows = [
        # B64U10/13: 2 families in 2013-2017, 4 in 2018-2022 -> +100%
        (1, "B64U10/13", 2014), (2, "b64u 10/13", 2015),
        (3, "B64U10/13", 2018), (4, "B64U10/13", 2019), (5, "B64U10/13", 2020), (6, "B64U10/13", 2022),
        # B64U20/80: 2 -> 1 -> -50%
        (7, "B64U20/80", 2013), (8, "B64U20/80", 2016), (9, "B64U20/80", 2021),
        # Two subgroups of B64C39/02 on one family count once; generic code
        (10, "B64C39/024", 2016), (11, "B64C39/024", 2020), (11, "B64C39/028", 2020),
        # New subfield (no past families): growth undefined
        (12, "G08G5/57", 2019), (13, "G08G5/57", 2020),
        # Outside the sector prefixes or outside the windows: ignored
        (14, "H04W4/40", 2020), (15, "B64U10/13", 2012),
    ]
    family_cpc = pd.DataFrame(rows, columns=["unit_id", "cpc", "year"])
    counts, fastest = subfield_growth(family_cpc, ["B64U", "B64C39/02", "G08G5/57"], 2022, generic=["B64C39/02"])
    assert counts.loc["B64U10/13", ["past_families", "recent_families"]].tolist() == [2, 4]
    assert counts.loc["B64U10/13", "growth_pct"] == pytest.approx(100)
    assert counts.loc["B64U20/80", "growth_pct"] == pytest.approx(-50)
    assert counts.loc["B64C39/02", ["past_families", "recent_families"]].tolist() == [1, 1]
    assert bool(counts.loc["B64C39/02", "generic"])
    assert math.isnan(counts.loc["G08G5/57", "growth_pct"])
    assert "H04W4/40" not in counts.index
    assert list(fastest.index) == ["B64U10/13"]   # generic code and undefined growth left out; median size rule
