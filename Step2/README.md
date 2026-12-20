# Step 2 — Competitive Landscape

[Project overview](../README.md) · [Analysis notebook](1-CompetitiveLandscape.ipynb) · [Shared configuration](../config/sector.yaml) · [PEST evidence](PEST.md)

Step 2 examines the structure and evolution of inventive activity in the flying-drone sector. It adapts the course's competitive-landscape methodology to the harmonized patent-family dataset and identifies the companies to be evaluated in the Present and Future Value Score analyses for Leonardo.

## Analytical scope

| Research question | Method |
| --- | --- |
| Is inventive activity concentrated or consolidating? | HHI, CR4, CR8, equivalent number of applicants, coefficient of variation, Gini coefficient and Lotka regression. |
| Who leads and who is entering? | Applicant portfolio rankings, first and last observed sector years, all-field filing history, entry and disappearance rates. |
| Which firms warrant valuation? | EP patent-family eligibility, client and licensing-firm exclusions, and portfolio-size screening. |
| Which technological subfields are growing? | CPC subfield growth across consecutive five-year periods. |
| Which external forces shape the sector? | Source-attributed political, economic, social and technological (PEST) analysis. |
| Are conclusions sensitive to the sector definition? | Full-dataset versus Wide Core comparison of concentration, leaders, entry and firm eligibility. |

## Run on TIP

Use the current integrated project checkout and the same environment and configuration as Step 0. No historical branch or `PATENT_RUN_ID` is required. See the [root README](../README.md) for shared setup instructions.

1. Ensure Step 0 data preparation, extraction and name harmonization have completed for the selected environment.
2. Check [`config/sector.yaml`](../config/sector.yaml). The production configuration (`v9`) uses `env: PROD`, priority years 2000–2025, and treats 2022 as the last complete year. The retrieval query ends in 2024.
3. Open [`1-CompetitiveLandscape.ipynb`](1-CompetitiveLandscape.ipynb) in TIP, restart the Python kernel and run all cells in order. The notebook requires the project's Python dependencies and the EPO TIP PATSTAT client for historical queries. Install the dependencies first (`requirements.txt`, which pins `adjustText`): the notebook does not install packages itself.
4. Check the printed coverage, filing-history coverage, firm eligibility and final output path. Save the executed notebook after a successful run.

### Inputs and data locations

All paths are resolved from the shared configuration, with the environment suffix (`prod` or `test`) where indicated.

| Configuration path | Required data |
| --- | --- |
| `paths.df_selected` | Selected family population (Parquet). |
| `paths.extract_dir/<env>/` | `families.parquet`, `tls224_cpc.parquet`, `tls201_appln.parquet`, `tls206_207_persons.parquet`. |
| `paths.harmonization_dir/<env>/` | `family_applicant_links.csv`, `applicants_harmonized.csv`, `applicant_entities.csv`. |
| Repository | `Step2/PEST.md` (section 2, PEST v2). |

The configured production data directories are `/home/jovyan/progetto/extract/prod`, `/home/jovyan/progetto/harmonization/prod` and `/home/jovyan/progetto/step2/prod`. The notebook creates the output directory if needed. TEST and PROD inputs must not be mixed.

The first historical lookup queries PATSTAT tables TLS206, TLS207 and TLS201 in batches, using positive PSN IDs where available and person IDs otherwise. For harmonized NAME/GROUP entities, the earliest result across mapped identifiers is retained. The notebook reuses `first_patent_year.parquet` after checking applicant IDs; it also caches all-field PSN portfolio sizes. If the identity mapping, source data or lookup rules change, review and regenerate affected caches even when entity IDs remain unchanged. Bulk patent extracts and generated run artifacts remain on TIP.

## Methodology and interpretation

**Concentration.** Each DOCDB family contributes one credit to each distinct harmonized applicant. Shares are normalized by the total number of applicant credits, not the number of unique families. HHI is reported on a 0–1 scale; CR4 and CR8 are percentages. All applicant types are included. Concentration is calculated for complete years and non-overlapping three-year windows; the shorter final period is retained in the table but excluded from the trend plot.

**Applicant dynamics.** Rankings use the full observed period, including incomplete years. Applicant type and country come from `applicant_entities.csv`. Incumbents first appear in the sector before 2015; entrants first appear from 2015 onwards. New-to-patenting measures use the earliest observed filing across all fields. Entry is left-censored at the start of the dataset. Disappearance means last observed sector filing, not firm closure, and is reported only through 2019 under the current configuration.

**Firm selection.** Companies must have at least five published EP patent families dated 2020–2022. Leonardo's own entities and configured patent-licensing firms are excluded. Large firms are the four largest EP drone filers in 2015–2022 or firms whose estimated all-field patent portfolio reaches 500 families. The size estimate uses PSN-level family counts (maximum across selected PSNs meeting the coverage threshold), not a complete consolidated corporate portfolio. Large firms are potential partners; smaller firms are screened as potential targets. The shared `firms_to_score.csv` defines the valuation population for Steps 3 and 4; subsequent eligibility and scoring requirements can reduce the number of firms with valid scores.

**Startup proxy.** A non-GROUP firm is flagged as a startup proxy when its earliest observed all-field filing is from 2010 onwards and its estimated all-field portfolio is below 500 families. This is an operational patent-based proxy, not a verified founding date or company-age measure.

**Technology growth.** Matching sector CPC symbols are grouped by their first two digits after the slash. Each family is counted once per subfield and may belong to multiple subfields. Growth compares 2013–2017 with 2018–2022. The top three require a positive baseline and a recent count at least equal to the eligible median. Generic codes `B64C39/02` and `B64U2101/00` are retained as references but excluded from the median and top-three selection.

**PEST.** The notebook reads the 13-force PEST v2 table directly from [`PEST.md`](PEST.md), retaining sources and geographic scope. Proposed priorities use Impact × Likelihood (each rated 1–3). The repository's older `pest.csv` is not the active input.

## Production results

The following indicators were reproduced in the Step 2 execution on 16 December 2026 using the final production dataset (configuration v9, commit `77be18b`). The final submission will be identified by the `v1.0-submission` release tag.

| Indicator | Result |
| --- | ---: |
| Extracted families | 118,448 |
| Families with applicants | 118,208 |
| Harmonized applicant entities | 44,604 |
| Family–applicant credits | 141,669 |
| Families with CPC classifications | 104,947 |
| HHI, 2000–2022 | 0.0012 |
| CR4 / CR8, 2000–2022 | 4.81% / 7.26% |
| Firms selected for valuation | 54 |

### Wide Core robustness

Wide Core is defined by the configured prefixes `B64U`, `B64C`, `G05D1/` and `G08G5/`. The analysis retains the full dataset as its primary population and uses the core subset for sensitivity testing.

| Measure | Full dataset | Wide Core |
| --- | ---: | ---: |
| HHI (2000–2022) | 0.0012 | 0.0015 |
| CR4 (2000–2022) | 4.81% | 5.07% |
| Families with a sector entrant (2022) | 42.34% | 46.3% |

Eleven of the top 15 applicants remain in both rankings; 49 of 54 selected firms retain at least five recent EP core families. The results support a fragmented inventive landscape under both definitions. The firm-eligibility check evaluates the original list rather than repeating the entire selection procedure.

## Generated outputs

Results are written to `paths.step2_dir/<env>/` (`/home/jovyan/progetto/step2/prod/` in PROD).

| Files | Contents |
| --- | --- |
| `coverage.csv` | Family, applicant and CPC coverage. |
| `concentration.csv`, `concentration_windows.csv` | Overall and period-specific concentration indicators. |
| `applicant_ranking.csv`, `top_applicants.csv`, `top_entrants.csv` | Applicant rankings and entrant tables. |
| `entry_exit.csv` | Annual activity, entry, disappearance and coverage. |
| `cpc_subfields.csv`, `fastest_subfields.csv` | Subfield counts and growth; fastest subfields feed Step 4. |
| `firms_to_score.csv` | Shared firm list for Steps 3 and 4. |
| `robustness_core_firms.csv` | Core eligibility comparison for selected firms. |
| `pest.csv` | Generated PEST v2 evidence table. |
| `concentration_trend.png`, `entry_exit.png`, `subfield_growth.png` | Presentation figures. |
| `first_patent_year.parquet`, `psn_size_all_fields_<family_count>.parquet` | Historical PATSTAT lookup caches. |

The helper modules [`inputs.py`](inputs.py), [`competition.py`](competition.py) and [`subfields.py`](subfields.py) implement input validation, concentration and entry calculations, and CPC growth analysis respectively.

## Limitations

Patent concentration is not product-market concentration. Patent-based entry, size and startup indicators depend on database coverage, harmonization and observed filing histories. The firm-size proxy may be affected by co-applicant PSN attribution and incomplete group coverage. Non-core families may still be relevant, including drone applications or records without CPC classifications. Recent filing years are affected by publication delays; growth estimates also depend on starting counts and classification changes. PEST scores are qualitative assessments, not statistical forecasts.

## Academic attribution

This analysis adapts the competitive-landscape tutorial by Grazia Sveva Ascione, Politecnico di Torino, drawing on original European Patent Office training material, for non-commercial teaching and learning. The EPO has not authorised the adaptation and accepts no responsibility for its correctness. See the [course tutorial](https://github.com/graziasveva/innovation-management-datascience26/blob/f1bca0b6ab2310d174cd9588c13f144b0e6492f1/tutorial_1/11_competitive_landscape.ipynb), [course terms](https://github.com/graziasveva/innovation-management-datascience26/blob/f1bca0b6ab2310d174cd9588c13f144b0e6492f1/LICENSE.md) and the course project brief.
