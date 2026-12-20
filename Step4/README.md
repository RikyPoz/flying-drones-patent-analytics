# Step 4 · Future score

Which drone firms are likely to matter in the next years, and which of them could Leonardo acquire or partner with? Step 4 scores every EP patent family on its chance of becoming highly cited, aggregates the scores per firm, and gives the x-axis of the Magic Quadrant (Step 5).

## Notebooks and run order

Run **Step 2 first**: it writes `firms_to_score.csv`, the firms scored here and in Step 3. Every path comes from `config/sector.yaml`. PATSTAT extracts and outputs stay outside the repository.

| # | Notebook | What it does | Reads | Writes (in `step4_dir/<env>`) | Time |
|---|---|---|---|---|---|
| 1 | `1-FutureScore.ipynb` | **The score.** Ingredients (Tutorial 5 + prior-art recency + `hot_growth`), rule-based score, prediction model (4 classifiers, logistic regression kept), patent → firm aggregation (`prudent_top3`), gap to Leonardo, quadrant | Step 0 extraction and 3b, Step 2 `firms_to_score.csv`, Step 3 `present_score.csv` (when available) | `family_features.parquet`, `future_score.csv`, `step4_firm_list.csv`, citation caches, figures | a few minutes (longer on the first run: PATSTAT queries, then cached) |
| 2 | `2-NewIngredients.ipynb` | Builds the candidate ingredients from the kick-off list: text novelty (Kelly et al. 2021), "hot" text neighbourhood, new words (Arts et al. 2021), `hot_growth` and `hot_early` (hot CPC subfields) | Step 0 extraction | `new_ingredients.parquet` | ~3 min |
| 3 | `3-Evaluation.ipynb` | **Does it work?** Each ingredient with a paired bootstrap, 3 train/test splits, the 2020-22 families, uncertainty of every firm's score, firms frozen at 2019, new aggregations, other model choices | outputs of 1 and 2 | `eval_*.csv`, `eval_*.png` | ~1 min |
| 4 | `4-FirmModel.ipynb` | **Can a firm-level method do better?** Panel model, multilevel model, "who is watching" (citations from the sector's leaders; links with Leonardo and its rivals) | outputs of 1 and 2, citation caches of 1 | `firm_model_*.csv`, `firm_model_*.png` | ~1 min |

## What we tried and what we kept

Patent level: average precision (AP) on the 2016-19 test families. Firm level: Spearman correlation with the highly cited EP families each firm filed in 2020-22, with firms frozen at 2019. Numbers from the final run of 15 Dec (frozen Step 0: 118,448 families, 5,636 with an EP application); the earlier run of 9 Dec (old extraction) gave the same picture.

| Attempt | Where | Result | Decision |
|---|---|---|---|
| Tutorial 5, 12 ingredients | 1, 3 §3 | AP 0.310 | base |
| + prior-art recency (Han et al. 2022) | 1, 3 §3 | **+0.018** (95% +0.010 to +0.025) | kept |
| + `hot_growth` (kick-off "early filing in hot subfields") | 2, 3 §3-4 | **+0.012** (95% +0.005 to +0.020), positive in all 3 splits | **kept** (AP 0.340) |
| + text novelty, hot text, new words | 2, 3 §3 | −0.004 to −0.001 | not kept |
| + `hot_early` | 2, 3 §3 | −0.003, not significant | not kept |
| + firm experience, firm track record | 3 §1b | −0.002 / +0.001 | not kept |
| + firm entrant | 3 §1b | **−0.019** (significant: its meaning changed after 2016) | not kept |
| recency weights, within-year ranks, ensemble of 4 classifiers | 3 §9 | +0.004 / −0.007 / −0.031 | logistic regression kept |
| multilevel model (firm effect) | 4 §3 | patent AP +0.007 here, −0.021 on 9 Dec data: unstable | not kept |
| Model on the 2020-22 families | 3 §5 | AP 0.31 vs 0.19 family size, 0.15 random | **patent score validated** |
| 5 aggregations of Tutorial 5, rule-based score | 3 §7 | best `sum` 0.34; `top3` 0.29; rules 0.11; volume **0.34** | none beats volume |
| `top3 shrunk`, **`prudent top3`**, quality + volume | 3 §8 | 0.28 / **0.32** / 0.34 | `prudent_top3` adopted for robustness (not proven better) |
| firm panel model (Poisson), with and without patent scores | 4 §2 | 0.34 / 0.38, not significant | not kept |
| citations from leaders, their share, panel + leaders | 4 §4 | 0.23 / −0.06 / 0.35 | not kept |
| links with Leonardo and its rivals | 4 §4 | 0.27 | not a forecast; descriptive input for Step 6 (fit with the client) |
| second outcome (share of highly cited), freeze at 2016 | 4 §6 | same picture | — |

**In one sentence:** the Tutorial 5 model is improved by two proven ingredients (prior-art recency and `hot_growth`), linked to the client (acquirable firms, EU/EEA, gap to Leonardo's portfolio), and checked at patent and firm level. The patent score works on years it never saw. At firm level, no method beats the plain patent count, so the firm score is presented as a description of each firm's best recent inventions, next to its patent count.

## What comes from where

- **Tutorial 5:** structure, 12 ingredients, target (top 20% of 3-year citations within the priority year), train/test/newest years, 4 classifiers, baselines, 5 aggregations, quadrant.
- **Our additions:** prior-art recency; `hot_growth`; link to the client (firm selection moved to Step 2, large/small from the data, acquirable, EU/EEA, gap score); `prudent_top3`; the whole validation (notebooks 3 and 4), including the firm-level test that the tutorial does not run.
