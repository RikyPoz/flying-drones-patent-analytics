# Data dictionary

Written by `data/make_sample.py` on 18 Dec 2026 from the **PROD** extraction (config `v9`, PATSTAT 2026 Autumn). Row counts and the share of filled values are computed on the full data; the examples come from the sample.

**Where the data are.** The full files stay on TIP (bulk PATSTAT extracts are not committed): `/home/jovyan/progetto/extract/prod/` (written by `Step0/3-DataExtractionAndCleaning`) and `/home/jovyan/progetto/harmonization/prod/` (written by `Step0/3b-NameHarmonization`). They are the input of `python run_all.py`. The Step 0 queries that produce them are in `Step0/1b-DataPreparation` and `Step0/3-DataExtractionAndCleaning`.

**Sample.** `data/sample/` holds every row of these files that belongs to 100 random families (seed 42), linked through families, applications and publications. Titles, abstracts and addresses are left out. The names and IDs of persons are replaced by a pseudonym (`INDIVIDUAL:<hash>`), consistently across files: inventors, and every applicant whose PATSTAT sector does not name an organisation (company, university, government, hospital). The sample shows the structure of the data; it does not reproduce the results.

**Unit of analysis.** The DOCDB family (`docdb_family_id`), dated by its earliest priority year (`priority_year`). Applications are patents of invention only (`counting.ipr_type: PI`); citations are counted on EP publications.

## Files

| File | One row is | Rows (full) | In sample | Written by |
| --- | --- | ---: | ---: | --- |
| `families` | one DOCDB family (the unit of analysis) | 118,448 | 100 | `Step0/3` |
| `tls201_appln` | one application (patents of invention only) of a selected family | 165,991 | 139 | `Step0/3` |
| `excluded_ipr_types` | one family member removed because it is not a patent of invention (utility model, design) | 907 | 1 | `Step0/3` |
| `tls224_cpc` | one (application, CPC symbol) pair | 1,238,566 | 977 | `Step0/3` |
| `tls206_207_persons` | one (application, person) link: applicant and/or inventor | 777,992 | 700 | `Step0/3` |
| `tls211_publications` | one publication of an EP application of the sector | 13,550 | 15 | `Step0/3` |
| `tls212_backward` | one backward patent citation made by an EP publication of the sector | 49,706 | 48 | `Step0/3` |
| `tls215_citn_categ` | one (backward citation, search-report category) pair | 54,873 | 61 | `Step0/3` |
| `tls212_forward` | one citation received by an EP publication of the sector from an EP publication | 2,132 | 2 | `Step0/3` |
| `tls231_legal_events` | one legal event (renewal fee, validation, lapse) of a granted EP application | 114,004 | 175 | `Step0/3` |
| `tls202_203_text` | one application with its title and abstract (not sampled: text) | 165,991 | text, not sampled | `Step0/3` |
| `family_abstract_en` | one family with an English title and abstract (not sampled: text) | 115,754 | text, not sampled | `Step0/3` |
| `family_applicant_links` | one (family, harmonized applicant) pair | 141,669 | 125 | `Step0/3b` |
| `applicant_entities` | one harmonized applicant (entity) | 44,604 | 116 | `Step0/3b` |
| `applicants_harmonized` | one (family, application, person) applicant record with its entity | 188,450 | 158 | `Step0/3b` |

## `families.parquet`

One row is one DOCDB family (the unit of analysis). Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `priority_year` | int64 | 100% | `2008` | Earliest valid priority (filing) year among the family members; the year used for families |
| `n_applications` | int64 | 100% | `3` | Patents of invention in the family |
| `n_offices` | int64 | 100% | `3` | Distinct filing offices among the family's patents of invention |
| `granted_any` | bool | 100% | `True` | At least one patent of invention of the family is granted |
| `core` | bool | 100% | `False` | Family has a CPC symbol starting with one of query.core_cpc (wide core: B64U, B64C, G05D1/, G08G5/) |

## `tls201_appln.parquet`

One row is one application (patents of invention only) of a selected family. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% | `316844264` | PATSTAT application ID (TLS201) |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `inpadoc_family_id` | int64 | 100% | `267548660` | INPADOC (extended) family ID: applications linked directly or indirectly by priorities |
| `appln_auth` | object | 100% | `IL` | Filing office (two-letter code, e.g. EP, US, CN, WO) |
| `appln_nr` | object | 100% | `20129709` | Application number at the office |
| `appln_kind` | object | 100% | `A` | Application kind (A = patent, W = PCT, U = utility model, ...) |
| `ipr_type` | object | 100% | `PI` | Type of right: PI patent of invention, UM utility model, DP design |
| `appln_filing_date` | object | 100% | `2009-10-01` | Filing date of this application |
| `appln_filing_year` | int64 | 100% | `2009` | Filing year of this application (application-level time column) |
| `earliest_filing_year` | int64 | 100% | `2008` | Earliest filing year among the priorities of this application (9999 = unknown) |
| `earliest_publn_year` | int64 | 100% | `2010` | Year of the first publication of this application (9999 = not published) |
| `granted` | object | 100% | `Y` | Y if the application has been granted |
| `docdb_family_size` | int64 | 100% | `3` | Applications in the DOCDB family, all offices and types (PATSTAT) |
| `nb_citing_docdb_fam` | int64 | 100% | `91` | DOCDB families citing this family (PATSTAT, all offices) |
| `nb_applicants` | int64 | 100% | `1` | Applicants of the application (PATSTAT) |
| `nb_inventors` | int64 | 100% | `0` | Inventors of the application (PATSTAT) |

## `excluded_ipr_types.parquet`

One row is one family member removed because it is not a patent of invention (utility model, design). Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% | `626897773` | PATSTAT application ID (TLS201) |
| `docdb_family_id` | int64 | 100% | `94736421` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `inpadoc_family_id` | int64 | 100% | `626897773` | INPADOC (extended) family ID: applications linked directly or indirectly by priorities |
| `appln_auth` | object | 100% | `TW` | Filing office (two-letter code, e.g. EP, US, CN, WO) |
| `appln_nr` | object | 100% | `113207454` | Application number at the office |
| `appln_kind` | object | 100% | `U` | Application kind (A = patent, W = PCT, U = utility model, ...) |
| `ipr_type` | object | 100% | `UM` | Type of right: PI patent of invention, UM utility model, DP design |
| `appln_filing_date` | object | 100% | `2024-07-11` | Filing date of this application |
| `appln_filing_year` | int64 | 100% | `2024` | Filing year of this application (application-level time column) |
| `earliest_filing_year` | int64 | 100% | `2024` | Earliest filing year among the priorities of this application (9999 = unknown) |
| `earliest_publn_year` | int64 | 100% | `2024` | Year of the first publication of this application (9999 = not published) |
| `granted` | object | 100% | `Y` | Y if the application has been granted |
| `docdb_family_size` | int64 | 100% | `2` | Applications in the DOCDB family, all offices and types (PATSTAT) |
| `nb_citing_docdb_fam` | int64 | 100% | `0` | DOCDB families citing this family (PATSTAT, all offices) |
| `nb_applicants` | int64 | 100% | `1` | Applicants of the application (PATSTAT) |
| `nb_inventors` | int64 | 100% | `4` | Inventors of the application (PATSTAT) |

## `tls224_cpc.parquet`

One row is one (application, CPC symbol) pair. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% | `280655400` | PATSTAT application ID (TLS201) |
| `cpc` | object | 100% | `G01S13/765` | CPC symbol without spaces (e.g. B64U10/13) |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `subclass` | object | 100% | `G01S` | CPC subclass: first 4 characters of the symbol (e.g. B64U) |
| `main_group` | object | 100% | `G01S13` | CPC main group: symbol before the slash (e.g. B64U10) |

## `tls206_207_persons.parquet`

One row is one (application, person) link: applicant and/or inventor. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% | `280655400` | PATSTAT application ID (TLS201) |
| `person_id` | int64 | 100% | `5211119` | PATSTAT person ID (TLS206): one spelling of a person at one office |
| `applt_seq_nr` | int64 | 100% | `4` | Position of the person among the applicants (0 = not an applicant) |
| `invt_seq_nr` | int64 | 100% | `0` | Position of the person among the inventors (0 = not an inventor) |
| `person_name` | object | 100% | `Honeywell International Inc.` | Name as filed (pseudonym for individual persons in the sample) |
| `psn_id` | int64 | 100% | `13077727` | PATSTAT Standardized Name ID: groups the spellings of a name across PATSTAT |
| `psn_name` | object | 100% | `HONEYWELL INTERNATIONAL` | PATSTAT standardized name (pseudonym for individual persons in the sample) |
| `psn_sector` | object | 64% | `COMPANY` | PATSTAT sector of the person: COMPANY, UNIVERSITY, GOV NON-PROFIT, HOSPITAL, INDIVIDUAL, ... |
| `han_id` | int64 | 100% | `1325123` | OECD HAN ID (harmonized applicant name) |
| `han_name` | object | 100% | `HONEYWELL INT INC` | OECD HAN name (pseudonym for individual persons in the sample) |
| `ctry` | object | 29% | `US` | Country code of the person |
| `person_address` | object | 3% |  | Address as filed (not in the sample) |
| `nuts` | object | 5% | `DK` | NUTS region code of the person's address (Europe) |
| `nuts_level` | int64 | 100% | `9` | Level of the NUTS code (0-3, 9 = not assigned) |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `is_applicant` | bool | 100% | `True` | applt_seq_nr > 0 |
| `is_inventor` | bool | 100% | `False` | invt_seq_nr > 0 |

## `tls211_publications.parquet`

One row is one publication of an EP application of the sector. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `pat_publn_id` | int64 | 100% | `548833665` | PATSTAT publication ID (TLS211) |
| `appln_id` | int64 | 100% | `542017672` | PATSTAT application ID (TLS201) |
| `publn_auth` | object | 100% | `EP` | Publication office |
| `publn_nr` | object | 100% | `3819213` | Publication number |
| `publn_kind` | object | 100% | `A1` | Publication kind code (EP: A1/A2 application, B1/B2 granted patent, ...) |
| `publn_date` | object | 100% | `2021-05-12` | Publication date |
| `publn_first_grant` | object | 100% | `N` | Y if this is the first grant publication of the application |

## `tls212_backward.parquet`

One row is one backward patent citation made by an EP publication of the sector. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `citing_appln_id` | int64 | 100% | `267548660` | Application of the citing publication |
| `pat_publn_id` | int64 | 100% | `277511477` | PATSTAT publication ID (TLS211) |
| `citn_replenished` | int64 | 100% | `0` | Citation replenished by the EPO from another source (TLS212) |
| `citn_id` | int64 | 100% | `3` | Citation number within the citing publication (TLS212) |
| `citn_origin` | object | 100% | `SEA` | Who added the citation: SEA search report, APP applicant, EXA examination, ISR PCT search, ... |
| `cited_pat_publn_id` | int64 | 100% | `280143234` | Cited publication |
| `cited_auth` | object | 100% | `WO` | Office of the cited publication |
| `cited_date` | object | 100% | `2006-11-23` | Date of the cited publication |
| `cited_appln_id` | int64 | 100% | `54572542` | Application of the cited publication |
| `cited_artificial` | bool | 100% | `False` | Cited publication is an artificial PATSTAT record (ID >= 900,000,001) |

## `tls215_citn_categ.parquet`

One row is one (backward citation, search-report category) pair. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `pat_publn_id` | int64 | 100% | `277511477` | PATSTAT publication ID (TLS211) |
| `citn_replenished` | int64 | 100% | `0` | Citation replenished by the EPO from another source (TLS212) |
| `citn_id` | int64 | 100% | `4` | Citation number within the citing publication (TLS212) |
| `citn_categ` | object | 100% | `X` | Search-report category: X very relevant alone, Y relevant in combination, A background, ... |

## `tls212_forward.parquet`

One row is one citation received by an EP publication of the sector from an EP publication. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `citing_pat_publn_id` | int64 | 100% | `524808529` | Citing publication |
| `cited_pat_publn_id` | int64 | 100% | `277511477` | Cited publication |
| `citn_origin` | object | 100% | `ISR` | Who added the citation: SEA search report, APP applicant, EXA examination, ISR PCT search, ... |
| `citing_appln_id` | int64 | 100% | `481545447` | Application of the citing publication |
| `citing_auth` | object | 100% | `EP` | Office of the citing publication |
| `citing_date` | datetime64[ns] | 100% | `2020-02-05 00:00:00` | Date of the citing publication |
| `cited_appln_id` | int64 | 100% | `267548660` | Application of the cited publication |
| `citing_in_sector` | bool | 100% | `True` | The citing application is itself in the sector extract |

## `tls231_legal_events.parquet`

One row is one legal event (renewal fee, validation, lapse) of a granted EP application. Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% | `267548660` | PATSTAT application ID (TLS201) |
| `event_code` | object | 100% | `PGFP` | INPADOC event code kept: PGFP renewal fee paid, VSFP validation, PG25 lapse |
| `fee_country` | object | 10% | `DE` | Country where the renewal fee was paid |
| `lapse_country` | object | 90% | `AL` | Country where the patent lapsed |
| `lapse_text` | object | 90% | `LAPSE BECAUSE OF FAILURE TO SUBMIT A TRA…` | Reason of the lapse (upper case) |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |

## `tls202_203_text.parquet`

One row is one application with its title and abstract (not sampled: text). Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `appln_id` | int64 | 100% |  | PATSTAT application ID (TLS201) |
| `appln_title` | object | 100% |  | Title (not in the sample) |
| `appln_title_lg` | object | 100% |  | Language of the title |
| `appln_abstract` | object | 98% |  | Abstract (not in the sample) |
| `appln_abstract_lg` | object | 98% |  | Language of the abstract |
| `docdb_family_id` | int64 | 100% |  | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |

## `family_abstract_en.parquet`

One row is one family with an English title and abstract (not sampled: text). Written by `Step0/3`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `docdb_family_id` | int64 | 100% |  | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `appln_title` | object | 100% |  | Title (not in the sample) |
| `appln_abstract` | object | 100% |  | Abstract (not in the sample) |

## `family_applicant_links.csv`

One row is one (family, harmonized applicant) pair. Written by `Step0/3b`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `entity_id` | object | 100% | `NAME:HONEYWELL INTERNATIONAL` | Harmonized applicant ID (Step0/3b): PSN:/PERSON: PATSTAT keys, NAME: dictionary names, GROUP: corporate groups |

## `applicant_entities.csv`

One row is one harmonized applicant (entity). Written by `Step0/3b`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `entity_id` | object | 100% | `GROUP:CHINA SOUTHERN POWER GRID` | Harmonized applicant ID (Step0/3b): PSN:/PERSON: PATSTAT keys, NAME: dictionary names, GROUP: corporate groups |
| `entity_name` | object | 100% | `CHINA SOUTHERN POWER GRID` | Display name of the harmonized applicant |
| `main_country` | object | 41% | `CN` | Most frequent country of the entity (one vote per family) |
| `main_sector` | object | 98% | `COMPANY` | Most frequent PATSTAT sector of the entity (one vote per family) |

## `applicants_harmonized.csv`

One row is one (family, application, person) applicant record with its entity. Written by `Step0/3b`.

| Column | Type | Filled | Example | Meaning |
| --- | --- | ---: | --- | --- |
| `docdb_family_id` | int64 | 100% | `41528728` | DOCDB family ID (PATSTAT): applications claiming exactly the same priorities |
| `appln_id` | int64 | 100% | `280655400` | PATSTAT application ID (TLS201) |
| `person_id` | int64 | 100% | `5211119` | PATSTAT person ID (TLS206): one spelling of a person at one office |
| `psn_id` | int64 | 100% | `13077727` | PATSTAT Standardized Name ID: groups the spellings of a name across PATSTAT |
| `entity_id` | object | 100% | `NAME:HONEYWELL INTERNATIONAL` | Harmonized applicant ID (Step0/3b): PSN:/PERSON: PATSTAT keys, NAME: dictionary names, GROUP: corporate groups |
| `standardized_name` | object | 100% | `HONEYWELL INTERNATIONAL` | Name used for the entity after harmonization |
| `psn_sector` | object | 100% | `COMPANY` | PATSTAT sector of the person: COMPANY, UNIVERSITY, GOV NON-PROFIT, HOSPITAL, INDIVIDUAL, ... |
| `person_ctry_code` | object | 43% | `US` | Country code of the person |
| `needs_manual_review` | bool | 100% | `True` | Identity flagged for review (merge or split of IDs, no dictionary match) |
| `identity_rule` | object | 100% | `dictionary_name_experimental` | Rule that gave the entity: baseline_fallback, dictionary_name_experimental, manual_alias_mapping |
| `pre_alias_entity_id` | object | 100% | `NAME:HONEYWELL INTERNATIONAL` | Entity before the reviewed alias mappings (Step0/validation/applicant_aliases.csv) |
| `baseline_entity_id` | object | 100% | `PSN:13077727` | Entity of the PATSTAT baseline (PSN/PERSON ID) before harmonization |
