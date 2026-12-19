# Flying Drones — Patent Analytics & Strategic Scouting

**Innovation Management · Politecnico di Torino · Academic year 2026/2027**

Academic consultancy case for **Leonardo** | EPO PATSTAT / TIP

## Overview

This project investigates the flying-drone technology sector through patent intelligence. Developed as an investment-bank consultancy simulation, it combines data engineering, natural language processing, applicant entity resolution, statistical analysis and machine learning to identify technology trajectories, competitive dynamics and potential acquisition or partnership opportunities for Leonardo.

The analysis follows the course project brief, connecting patent-level evidence to firm-level technological valuation and strategic assessment. Patent indicators are used as proxies for inventive activity and technological capabilities, rather than as direct measures of revenue, financial value or acquisition feasibility.

The results below are based on the integrated analytical snapshot (configuration `v9`). The final submission will be identified by the `v1.0-submission` release tag.

## Contents

- [Answers to the client](#answers-to-the-client)
- [Research objectives](#research-objectives)
- [Analytical pipeline](#analytical-pipeline)
- [Repository structure](#repository-structure)
- [Methodology](#methodology)
- [Results and robustness](#results-and-robustness)
- [Getting started](#getting-started)
- [Reproducing the analysis](#reproducing-the-analysis)
- [Limitations](#limitations)
- [Academic context and data use](#academic-context-and-data-use)

## Answers to the client

Short answers to Leonardo's questions, from the saved outputs (details and caveats in the pitch deck and the technical appendix):

- **Size and growth.** 118,448 DOCDB families (priority years 2000–2024). Drone patenting grew about six times faster than patenting overall: CAGR +30.1% vs +5.0% (families, 2005–2022).
- **Where.** Chinese filings dominate: 66.5% of families once missing applicant countries are imputed (15.1% from applicant countries alone); the CN office receives 48.7% of applications.
- **Segments.** Military uses, charging, aircraft manufacturing and maintenance (`B64F5`) and cargo handling (`B64D9`) are growing; toys, photography and remote control are fading.
- **Competition.** A fragmented field: HHI 0.0012, CR4 4.8%. Most applicants entered after 2015.
- **Recommendation.** Co-develop with **Zipline** now (niche player with a strong delivery portfolio) and take a minority stake if the pilot works; partner with the Leaders rather than buy them; keep **Aeronext** (Visionary) and Beta Air, Wingcopter and Pablo Air (no valid present score) on a watch list. These are screening results from patents, not acquisition decisions: business, legal and financial due diligence comes first.

## Research objectives

1. Characterize the size, growth and geographical distribution of flying-drone patenting.
2. Identify growing and fading technological segments and interpret appropriability patterns.
3. Assess inventive concentration, leading applicants and emerging firms.
4. Evaluate firms' current technological strength and potential future patent impact.
5. Combine valuation and technology-portfolio evidence to screen strategic opportunities for Leonardo.

## Analytical pipeline

```mermaid
%%{init: {"htmlLabels": false, "flowchart": {"nodeSpacing": 35, "rankSpacing": 45, "curve": "linear"}}}%%
flowchart TD
    L["Literature Review<br/>Scope and Keywords"]
    A["Step 0<br/>Patent Retrieval and Validation"]
    B["Step 0<br/>Extraction and Harmonization"]
    C["Step 1<br/>Sector and Technology Trends"]
    D["Step 2<br/>Competitive Landscape"]
    E["Step 3<br/>Present Value Score"]
    F["Step 4<br/>Future Value Score"]
    G["Step 5<br/>Magic Quadrant"]
    H["Step 6<br/>Strategic Assessment"]

    L --> A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    F --> H
    B --> H

    classDef preparation fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef analysis fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef valuation fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef neutral fill:#F1F5F9,stroke:#64748B,color:#334155

    class L neutral
    class A,B preparation
    class C,D analysis
    class E,F valuation
    class G,H decision
```

The shared unit of analysis is the DOCDB patent family. Extraction and harmonization provide common data to the downstream analyses; the firm list produced by Step 2 links the valuation stages. Step 5 reads the exported present and future scores; Step 6 uses the selected candidate list, client portfolio and sector extracts to support the strategic assessment.

## Repository structure

```text
.
├── config/
│   └── sector.yaml                # Shared parameters and data paths
├── data/                          # Data dictionary and a small sample of the extracts
├── literature/                    # Scope and keyword justification
├── Step0/                         # Retrieval, validation and extraction
│   └── validation/                # Validation records and alias mappings
├── Step1/                         # Landscape, fading and secrecy
├── Step2/                         # Competition, screening and PEST
│   ├── competition.py
│   ├── inputs.py
│   └── subfields.py
├── Step3/                         # Present score and sensitivity analysis
├── Step4/                         # Future score and predictive evaluation
├── Step5/                         # Magic Quadrant
├── Step6/                         # Strategic portfolio comparison
├── run_all.py                     # One command: cleaned extracts → all tables and figures
├── requirements.txt               # Python dependencies
├── tests/                         # Unit tests of the indicator functions
└── README.md
```

Selected analytical files are linked in the execution table below. Temporary drafts and notebook checkpoints are intentionally omitted from the tree.

## Methodology

### Step 0 — Dataset construction and entity resolution

The sector population is retrieved from PATSTAT using SQL queries that combine technology classifications (CPC/IPC) and keywords. The literature analysis supports the starting year and search vocabulary. Applications are consolidated at DOCDB family level to reduce repeated counting of the same invention. Semantic relevance is explored using Sentence-BERT and cosine similarity between patent text and the sector description. The production configuration disables the semantic exclusion threshold (`tau_filter: -1.0`), retaining eligible query families, including those without a usable similarity score.

Relevance is assessed through LLM-based labeling and second-model agreement analysis. Structured extraction retrieves applicant identities, family members, technology classifications, citations, publications and legal-event information.

Name harmonization combines PATSTAT standardized identities, PSN/person identifiers, Unicode and legal-suffix normalization, distinctive-keyword and fuzzy-string matching, portfolio overlap and reviewed alias mappings. Corporate-group consolidation is applied using the configured ownership convention. This reduces fragmentation of applicant identities and improves the consistency of concentration measures and company-level patent portfolios.

### Step 1 — Sector and technological trajectories

The landscape analysis describes family and application volumes, compound annual growth rates (CAGR), technology composition, filing offices and applicant geography. Fractional counting supports geographic and technological comparisons where multiple assignments occur. Growth and fading are evaluated across complete-year windows, while patenting patterns are interpreted in the context of appropriability and secrecy. Recent incomplete years and missing classifications are treated explicitly.

### Step 2 — Competitive landscape

Competition is assessed using applicant rankings, Herfindahl–Hirschman Index (HHI), concentration ratios (CR4/CR8), inequality measures and entry/disappearance indicators. Shares are based on distinct family–applicant credits; the resulting concentration describes inventive activity, not product-market shares.

Historical PSN-based patent lookup helps distinguish entrants to the sector from applicants new to patenting. A startup proxy combines recent all-field patenting history with a small patent portfolio. CPC subfield growth and sourced PEST analysis complement the competition indicators. Eligible companies are exported to a shared firm list for valuation.

### Step 3 — Present Value Score

Current technological strength is assessed across four dimensions: **influence**, **volume**, **success** and **globalization**. These capture citation impact, sector presence, grant outcomes and the breadth of geographical patent protection. The analysis compares weighted aggregation with Reciprocal Rank Fusion (RRF) and evaluates alternative indicators and weights. The exported score uses equal-weight RRF, year-cohort-normalized citations and a minimum of ten eligible families in the 2010–2020 scoring window. The forward-citation window is three years.

### Step 4 — Future Value Score

Supervised models estimate the probability that a patent family will achieve relatively high citation impact within its priority-year cohort over a three-year outcome window. The final model uses 14 features describing the invention team, patent family, backward citations, scientific references, technological originality, recombination and breadth, including prior-art recency and historical subfield growth (`hot_growth`). Chronological training and testing are used instead of random splitting.

Logistic regression, random forest, support vector machines and boosted trees are compared against family-size, originality, novelty and random-ranking baselines. Rule-based scoring, continuous-target regression, additional text-based features and firm-level models are also evaluated. The final firm score uses `prudent_top3`: the 10th percentile of the mean of the three highest predicted probabilities over 500 resamples of a firm’s newest families, normalized to an average score of 100. This conservative aggregation reduces dependence on a single high-scoring patent. Firm-level forecasting tests do not establish an improvement over patent volume; the firm score is therefore a descriptive indicator of recent invention quality, not a validated firm-level forecast. See the [Step 4 evaluation summary](Step4/README.md).

### Steps 5–6 — Strategic screening

The Magic Quadrant combines Future Score (horizontal axis) and Present Score (vertical axis) to compare established and emerging firms. The separate Step 5 notebook uses a future-score threshold of 100 and the median present score among all scored firms (70.2 in the saved run). Eligibility, ownership and geographic constraints inform candidate screening; firms lacking a reliable present score are identified separately rather than assigned a zero score.

The strategic assessment compares Leonardo’s technology portfolio with candidate portfolios through bidirectional CPC overlap, technology gaps and patent-based VRIO profiles. The overlap matrix addresses the integration paradox: common knowledge may facilitate absorption but also duplicate capabilities. Rarity and imitability are approximated by CPC-group patent shares and competing applicants. These proxies inform acquisition-versus-partnership analysis; organizational capability and actual imitation barriers require separate qualitative evidence. The repository provides screening evidence rather than a finalized acquisition decision.

## Results and robustness

The following indicators summarize the saved analytical outputs under configuration `v9`. They should be checked against the final submitted notebooks before release.

| Indicator | Saved result |
| --- | ---: |
| Selected DOCDB families | 118,448 |
| Wide Core families | 60,440 (51.0%) |
| Harmonized applicant entities | 44,604 |
| Approved alias mappings | 182 |
| HHI — full / Wide Core | 0.0012 / 0.0015 |
| CR4 — full / Wide Core | 4.81% / 5.07% |
| Firms eligible for valuation | 54 |
| Firms receiving a Present Score | 45 |
| Best classifier | Logistic regression |
| ROC-AUC (2016–2019 test) | 0.661 |
| Average Precision (AP, 2016–2019 test) | 0.340 |
| Family-size baseline AP | 0.247 |
| Random-ranking AP | 0.186 |
| Present Score full/core Spearman correlation | 0.87 (43 jointly scored firms) |
| Future Score narrow/wide core Spearman correlation | 0.91 / 0.95 |
| Smaller-firm candidates retained in both core checks | 6 of 6 |
| Firms displayed / placed in Magic Quadrant | 10 / 7 |

The Wide Core definition (`B64U`, `B64C`, `G05D1/`, `G08G5/`) flags families matching the configured CPC prefixes without removing other families. The narrow definition uses the query CPC prefixes (`B64U`, `B64C39/024`, `G08G5/57`). Core-only comparisons test the sensitivity of the landscape and firm rankings to the technology perimeter. The Future Score robustness exercise reaggregates existing predictions; it is not full model retraining. The six smaller-firm candidates are Beta Air, AutoFlight, Aeronext, Zipline, Wingcopter and Pablo Air. Aeronext is placed among Visionaries, AutoFlight among Leaders and Zipline among Niche Players; Beta Air, Wingcopter and Pablo Air lack a valid present score and remain watchlist candidates. These are screening classifications, not acquisition decisions.

At patent level, the selected model improves AP by approximately 38% relative to the family-size baseline. The additional prior-art recency and `hot_growth` features improve AP from 0.310 (tutorial ingredients) to 0.340 in the reported ablation; the latest-cohort check (2020–2022) reports AP approximately 0.31 and ROC-AUC 0.68. Firm-level evaluation does not establish a statistically reliable improvement over patent-volume baselines.

Relevance (precision) is reported as 0.84 (GPT labels, 2c), 0.603 (Claude as second model) and 0.662 (the 8 disagreements decided by a team member): two model-dependent estimates plus an adjudicated one, not a range, describing retrieval quality under different judgments. ROC-AUC describes predictive discrimination; AP summarizes precision–recall performance; Spearman correlation measures rank agreement. These measures answer different questions and are not interchangeable.

## Getting started

### Prerequisites

Use an authorized EPO Technology Intelligence Platform (TIP) environment with PATSTAT access and a Python/Jupyter kernel supporting `epo.tipdata.patstat.PatstatClient`. Reproducing semantic-scoring and LLM-labeling experiments may require additional compute, authorized data transfer and API credentials. Cached reviewed judgments can be reused where appropriate.

```bash
git clone https://github.com/RikyPoz/flying-drones-patent-analytics.git
cd flying-drones-patent-analytics
python -m pip install -r requirements.txt
```

Install packages within the intended environment before running the notebooks: they no longer install packages themselves (except the Colab notebook `1c`, which pins its two packages). The dependencies `cleanco==2.3`, `rapidfuzz==3.14.7` and `shap==0.54.1` are pinned in [requirements.txt](requirements.txt). The dependency file does not replace the managed TIP/PATSTAT client.

### Configuration

Review [config/sector.yaml](config/sector.yaml) before execution. Configuration `v9` uses PATSTAT 2026 Autumn (as recorded in the YAML), `PROD`, a 2000–2024 filing-query interval, an analysis horizon through 2025, and 2022 as the last complete year. The firm screening period is 2020–2022, requiring at least five recent EP families. The Present Score window is 2010–2020 with at least ten eligible families.

Set data paths to your authorized working directory. Keep TEST and PROD selections, intermediate files and caches separate. Confirm the PATSTAT edition and configuration version for the final run.

## Reproducing the analysis

### One command

Every table and figure is regenerated from the cleaned extracts with one command, run on TIP from the repository folder:

```bash
python -m pip install -r requirements.txt
python run_all.py
```

`run_all.py` reads `config/sector.yaml`, checks that the Step 0 extracts of the configured `env` exist, and runs applicant name harmonization (`Step0/3b`) and Steps 1–6 in the order of the table below. Each notebook runs in a fresh kernel (papermill) from its own folder and is saved in place with its new outputs; tables and figures are written to the folders listed under [Generated data](#generated-data). The script stops at the first error and names the failing cell. A record of the run (commit, configuration version, duration of each notebook) is saved to `outputs/run_all_log.json`.

| Command | Effect |
| --- | --- |
| `python run_all.py --list` | Show the plan and check the inputs without running anything |
| `python run_all.py --from step4` | Resume from a stage after a failure, reusing earlier outputs |
| `python run_all.py --only step5` | Run a single stage |
| `python run_all.py --output-dir /home/jovyan/progetto/executed` | Save the executed notebooks there and leave the committed ones unchanged |

Steps 1–4 still query PATSTAT for data outside the extracts (citations, firm size, first patent year) and cache the results next to their outputs, so the command requires the TIP environment. `Step3/2-RobustnessCore` reruns Step 3 on all and on core-only families. The Step 0 retrieval (query, SBERT scoring, LLM validation) and the extraction are not part of the command, since they require PATSTAT extraction, Colab and API credentials; their queries are versioned in `Step0/`.

### Notebook order

To run the notebooks one at a time instead, follow the dependency order below, using a fresh kernel for each stage. The following table reflects the integrated analytical snapshot.

| Stage | Notebook | Main inputs and outputs |
| --- | --- | --- |
| Scope | [Literature analysis](literature/literature_start_year_keywords.ipynb) | Scientific literature → scope and keywords |
| 0 | [Query diagnostics](Step0/1a-QueryDiagnostics.ipynb), [Data preparation](Step0/1b-DataPreparation.ipynb) | PATSTAT/config → candidate families and semantic-scoring input |
| 0 | [SBERT scoring](Step0/1c_SbertScoring_Colab.ipynb) | Text input → scored file; resume data preparation to create `df_selected.parquet` |
| 0 | [Validation helpers](Step0/2-DataValidation.ipynb), [PROD validation](Step0/2c-ProdValidation.ipynb), [Second-model check](Step0/2b-LLMHandCheck.ipynb) | Selection and labels → validation tables and agreement estimates |
| 0 | [Extraction](Step0/3-DataExtractionAndCleaning.ipynb) | Selected families → structured extracts and core flag |
| 0 | [Name harmonization](Step0/3b-NameHarmonization.ipynb) | Applicant extracts and reviewed aliases → harmonized entity and family links |
| 1 | [General description](Step1/1-GeneralDescription.ipynb), [Fading and secrecy](Step1/1b-FadingAndSecrecy.ipynb) | Extracts → landscape tables and figures |
| 2 | [Competitive landscape](Step2/1-CompetitiveLandscape.ipynb) | Extracts, harmonization and [PEST](Step2/PEST.md) → competition indicators and `firms_to_score.csv` |
| 3 | [Present score](Step3/1-PresentValueScore.ipynb), [Core robustness](Step3/2-RobustnessCore.ipynb) | Firm list and extracts → `present_score.csv` and sensitivity comparisons |
| 4 | [Future score](Step4/1-FutureScore.ipynb) | Firm list, patent features and present scores → `family_features.parquet`, `future_score.csv`, `step4_firm_list.csv` and citation caches |
| 4 | [New ingredients](Step4/2-NewIngredients.ipynb), [Evaluation](Step4/3-Evaluation.ipynb), [Firm model](Step4/4-FirmModel.ipynb) | Extracts and Step 4 scores/features → `new_ingredients.parquet`, evaluation and firm-model diagnostics |
| 5 | [Magic Quadrant](Step5/1-MagicQuadrant.ipynb) | Present and future scores, Step 4 firm list → `quadrant_table.csv` and quadrant figures |
| 6 | [Acquirer–target overlap](Step6/1-Overlap.ipynb) | Step 4 client portfolio and firm list, extracts and harmonization → `acquirer_target_overlap.csv`, `candidate_profiles.csv` and overlap matrix |

For the validation workflow, run PROD validation before the second-model comparison. The helper notebook is invoked by the validation notebooks. Literature and diagnostic experiments support the chosen retrieval design and do not need to be rerun for every downstream analysis.

### Generated data

The default TIP data root is `/home/jovyan/progetto/`, with environment-specific directories such as `extract/prod`, `harmonization/prod`, `step2/prod`, `step3/prod`, `step4/prod`, `step5/prod` and `step6/prod` (the last two use fallback paths derived from the Step 4 data root). Key harmonization files are `family_applicant_links.csv`, `applicant_entities.csv` and `applicants_harmonized.csv`.

Ensure the firm IDs in `firms_to_score.csv` are consistent with both score tables. Rebuild or validate caches whenever the source population, identifier lookup, configuration or feature methodology changes. Save final outputs and record the actual submission commit (`git rev-parse HEAD`) for reproducibility. Bulk PATSTAT extracts and credentials remain outside version control.

Every file and column of the extracts and harmonization outputs is described in [data/DATA_DICTIONARY.md](data/DATA_DICTIONARY.md). `data/sample/` holds all their rows for 100 random families, without titles, abstracts or addresses and with individual persons pseudonymised, to show the structure of the data. Both are written on TIP from the full files with `python data/make_sample.py`.

### Tests

The main indicator functions have unit tests (35 in all) on small toy data with answers worked out by hand (`tests/`): fractional counting, CAGR and fading classes (Step 1); HHI, CR4/CR8, Gini, entry and subfield growth (Step 2); forward citations, cohort normalisation and the weighted-mean and RRF scores (Step 3); precision at k, the `prudent_top3` firm score, CPC areas and year roles (Step 4); quadrant boxes (Step 5); CPC main groups and RTA (Step 6). The tests load the functions directly from the committed notebooks and modules, so they check the code that produces the results. They need no PATSTAT access and run in a few seconds:

```bash
python -m pytest tests -q
```

## Limitations

- **Retrieval validation:** LLM judgments are not human ground truth. The second-model estimate is adjusted from a subsample, not an independent population estimate; disagreement does not define a confidence interval for true precision. The saved validation uses an earlier 115,491-family population; its recall refers to the retrieved pool, not all relevant PATSTAT families.
- **Data coverage:** Publication delays, missing CPC assignments and uneven geographic coverage affect comparisons. Non-core families are not necessarily irrelevant.
- **Identity resolution:** Unresolved aliases and corporate ownership conventions may affect firm-level indicators.
- **Predictive validity:** Historical availability of citations and classifications, test-period model selection and limited sample size constrain interpretation of performance. Firm-level tests do not establish predictive gains beyond patent volume, and scores for small portfolios have substantial uncertainty.
- **Strategic inference:** Patent scores capture only selected dimensions of technological strength. Missing scores reflect insufficient evidence, and business, legal and financial due diligence is necessary before any acquisition decision.

## Academic context and data use

Developed for the Innovation Management course at Politecnico di Torino under Prof. Grazia Sveva Ascione. The work builds on the course tutorials, cited research and EPO PATSTAT resources. The course project brief, literature analysis, notebooks, PEST evidence and client profile document the academic and methodological context.

PATSTAT access, reuse and redistribution remain subject to the applicable EPO and course terms. This repository supports an academic consultancy simulation; it does not represent an official investment recommendation or endorsement by Leonardo or the EPO.
