#!/usr/bin/env python3
"""Write the committed data sample and the data dictionary from the cleaned extracts (run on TIP).

    python data/make_sample.py            # 100 random families (seed 42)
    python data/make_sample.py --families 200

Reads the extracts (Step0/3) and the harmonization files (Step0/3b) of the `env` in config/sector.yaml and writes
  data/sample/<file>.csv     every row of those files that belongs to the sampled families
  data/DATA_DICTIONARY.md    every file and column: meaning, type, share filled, example (counts on the full data)

Bulk PATSTAT extracts stay on TIP. The sample leaves out titles, abstracts and addresses, and replaces the names
and IDs of persons (inventors, and applicants whose PATSTAT sector does not name an organisation) with a
pseudonym; companies, universities, government bodies and hospitals keep their names. The sample shows the structure of the data: it does not reproduce the results.
"""
from __future__ import annotations

import argparse
import hashlib
from datetime import date
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data"

# file -> (folder key, what one row is, written by)
FILES = {
    "families":            ("extract", "one DOCDB family (the unit of analysis)", "Step0/3"),
    "tls201_appln":        ("extract", "one application (patents of invention only) of a selected family", "Step0/3"),
    "excluded_ipr_types":  ("extract", "one family member removed because it is not a patent of invention (utility model, design)", "Step0/3"),
    "tls224_cpc":          ("extract", "one (application, CPC symbol) pair", "Step0/3"),
    "tls206_207_persons":  ("extract", "one (application, person) link: applicant and/or inventor", "Step0/3"),
    "tls211_publications": ("extract", "one publication of an EP application of the sector", "Step0/3"),
    "tls212_backward":     ("extract", "one backward patent citation made by an EP publication of the sector", "Step0/3"),
    "tls215_citn_categ":   ("extract", "one (backward citation, search-report category) pair", "Step0/3"),
    "tls212_forward":      ("extract", "one citation received by an EP publication of the sector from an EP publication", "Step0/3"),
    "tls231_legal_events": ("extract", "one legal event (renewal fee, validation, lapse) of a granted EP application", "Step0/3"),
    "tls202_203_text":     ("extract", "one application with its title and abstract (not sampled: text)", "Step0/3"),
    "family_abstract_en":  ("extract", "one family with an English title and abstract (not sampled: text)", "Step0/3"),
    "family_applicant_links": ("harmonization", "one (family, harmonized applicant) pair", "Step0/3b"),
    "applicant_entities":     ("harmonization", "one harmonized applicant (entity)", "Step0/3b"),
    "applicants_harmonized":  ("harmonization", "one (family, application, person) applicant record with its entity", "Step0/3b"),
}
TEXT_FILES = {"tls202_203_text", "family_abstract_en"}
DROP_COLUMNS = {"appln_title", "appln_abstract", "person_address"}

COLUMNS = {
    # identifiers
    "docdb_family_id": "DOCDB family ID (PATSTAT): applications claiming exactly the same priorities",
    "inpadoc_family_id": "INPADOC (extended) family ID: applications linked directly or indirectly by priorities",
    "appln_id": "PATSTAT application ID (TLS201)",
    "person_id": "PATSTAT person ID (TLS206): one spelling of a person at one office",
    "pat_publn_id": "PATSTAT publication ID (TLS211)",
    "citn_id": "Citation number within the citing publication (TLS212)",
    "citn_replenished": "Citation replenished by the EPO from another source (TLS212)",
    # families
    "priority_year": "Earliest valid priority (filing) year among the family members; the year used for families",
    "n_applications": "Patents of invention in the family",
    "n_offices": "Distinct filing offices among the family's patents of invention",
    "granted_any": "At least one patent of invention of the family is granted",
    "core": "Family has a CPC symbol starting with one of query.core_cpc (wide core: B64U, B64C, G05D1/, G08G5/)",
    # applications
    "appln_auth": "Filing office (two-letter code, e.g. EP, US, CN, WO)",
    "appln_nr": "Application number at the office",
    "appln_kind": "Application kind (A = patent, W = PCT, U = utility model, ...)",
    "ipr_type": "Type of right: PI patent of invention, UM utility model, DP design",
    "appln_filing_date": "Filing date of this application",
    "appln_filing_year": "Filing year of this application (application-level time column)",
    "earliest_filing_year": "Earliest filing year among the priorities of this application (9999 = unknown)",
    "earliest_publn_year": "Year of the first publication of this application (9999 = not published)",
    "granted": "Y if the application has been granted",
    "docdb_family_size": "Applications in the DOCDB family, all offices and types (PATSTAT)",
    "nb_citing_docdb_fam": "DOCDB families citing this family (PATSTAT, all offices)",
    "nb_applicants": "Applicants of the application (PATSTAT)",
    "nb_inventors": "Inventors of the application (PATSTAT)",
    # CPC
    "cpc": "CPC symbol without spaces (e.g. B64U10/13)",
    "subclass": "CPC subclass: first 4 characters of the symbol (e.g. B64U)",
    "main_group": "CPC main group: symbol before the slash (e.g. B64U10)",
    # persons
    "applt_seq_nr": "Position of the person among the applicants (0 = not an applicant)",
    "invt_seq_nr": "Position of the person among the inventors (0 = not an inventor)",
    "person_name": "Name as filed (pseudonym for individual persons in the sample)",
    "psn_id": "PATSTAT Standardized Name ID: groups the spellings of a name across PATSTAT",
    "psn_name": "PATSTAT standardized name (pseudonym for individual persons in the sample)",
    "psn_sector": "PATSTAT sector of the person: COMPANY, UNIVERSITY, GOV NON-PROFIT, HOSPITAL, INDIVIDUAL, ...",
    "han_id": "OECD HAN ID (harmonized applicant name)",
    "han_name": "OECD HAN name (pseudonym for individual persons in the sample)",
    "ctry": "Country code of the person",
    "person_ctry_code": "Country code of the person",
    "person_address": "Address as filed (not in the sample)",
    "nuts": "NUTS region code of the person's address (Europe)",
    "nuts_level": "Level of the NUTS code (0-3, 9 = not assigned)",
    "is_applicant": "applt_seq_nr > 0",
    "is_inventor": "invt_seq_nr > 0",
    # publications and citations
    "publn_auth": "Publication office",
    "publn_nr": "Publication number",
    "publn_kind": "Publication kind code (EP: A1/A2 application, B1/B2 granted patent, ...)",
    "publn_date": "Publication date",
    "publn_first_grant": "Y if this is the first grant publication of the application",
    "citing_appln_id": "Application of the citing publication",
    "citing_pat_publn_id": "Citing publication",
    "citing_auth": "Office of the citing publication",
    "citing_date": "Date of the citing publication",
    "citing_in_sector": "The citing application is itself in the sector extract",
    "cited_pat_publn_id": "Cited publication",
    "cited_appln_id": "Application of the cited publication",
    "cited_auth": "Office of the cited publication",
    "cited_date": "Date of the cited publication",
    "cited_artificial": "Cited publication is an artificial PATSTAT record (ID >= 900,000,001)",
    "citn_origin": "Who added the citation: SEA search report, APP applicant, EXA examination, ISR PCT search, ...",
    "citn_categ": "Search-report category: X very relevant alone, Y relevant in combination, A background, ...",
    # legal events
    "event_code": "INPADOC event code kept: PGFP renewal fee paid, VSFP validation, PG25 lapse",
    "fee_country": "Country where the renewal fee was paid",
    "lapse_country": "Country where the patent lapsed",
    "lapse_text": "Reason of the lapse (upper case)",
    # harmonization
    "entity_id": "Harmonized applicant ID (Step0/3b): PSN:/PERSON: PATSTAT keys, NAME: dictionary names, GROUP: corporate groups",
    "entity_name": "Display name of the harmonized applicant",
    "main_country": "Most frequent country of the entity (one vote per family)",
    "main_sector": "Most frequent PATSTAT sector of the entity (one vote per family)",
    "standardized_name": "Name used for the entity after harmonization",
    "needs_manual_review": "Identity flagged for review (merge or split of IDs, no dictionary match)",
    "identity_rule": "Rule that gave the entity: baseline_fallback, dictionary_name_experimental, manual_alias_mapping",
    "pre_alias_entity_id": "Entity before the reviewed alias mappings (Step0/validation/applicant_aliases.csv)",
    "baseline_entity_id": "Entity of the PATSTAT baseline (PSN/PERSON ID) before harmonization",
    # text (described, not sampled)
    "appln_title": "Title (not in the sample)",
    "appln_title_lg": "Language of the title",
    "appln_abstract": "Abstract (not in the sample)",
    "appln_abstract_lg": "Language of the abstract",
}


def pseudonym(value) -> str:
    return "INDIVIDUAL:" + hashlib.sha1(str(value).encode()).hexdigest()[:10]


ORGANISATION = ("COMPANY", "UNIVERSITY", "GOV", "HOSPITAL")


def is_individual(sector: pd.Series) -> pd.Series:
    """Treated as a private person unless the PATSTAT sector clearly names an organisation (empty = person)."""
    s = sector.astype("string").str.upper().fillna("")
    organisation = s.str.contains("|".join(ORGANISATION)) & ~s.str.contains("INDIVIDUAL")
    return ~organisation


def build_sample(data: dict, n: int, seed: int) -> dict:
    fams = data["families"]["docdb_family_id"].drop_duplicates().sample(n=min(n, len(data["families"])), random_state=seed)
    fams = set(fams)
    by_family = lambda df: df[df["docdb_family_id"].isin(fams)]
    out = {name: by_family(df) for name, df in data.items()
           if name not in TEXT_FILES and "docdb_family_id" in df.columns}
    appln_ids = set(out["tls201_appln"]["appln_id"])
    if "tls211_publications" in data:
        out["tls211_publications"] = data["tls211_publications"][data["tls211_publications"]["appln_id"].isin(appln_ids)]
    if "tls212_backward" in data:
        out["tls212_backward"] = data["tls212_backward"][data["tls212_backward"]["citing_appln_id"].isin(appln_ids)]
        if "tls215_citn_categ" in data:
            pubs = set(out["tls212_backward"]["pat_publn_id"])
            out["tls215_citn_categ"] = data["tls215_citn_categ"][data["tls215_citn_categ"]["pat_publn_id"].isin(pubs)]
    if "tls212_forward" in data:
        out["tls212_forward"] = data["tls212_forward"][data["tls212_forward"]["cited_appln_id"].isin(appln_ids)]
    if "applicant_entities" in data and "family_applicant_links" in out:
        ents = set(out["family_applicant_links"]["entity_id"])
        out["applicant_entities"] = data["applicant_entities"][data["applicant_entities"]["entity_id"].isin(ents)]

    # Privacy: no text or addresses; pseudonyms for individual persons, consistent across files.
    out = {k: v.drop(columns=[c for c in DROP_COLUMNS if c in v.columns]).copy() for k, v in out.items()}
    individual_ids = set()
    if "applicant_entities" in out:
        e = out["applicant_entities"]
        individual_ids |= set(e.loc[is_individual(e["main_sector"]), "entity_id"])
    if "applicants_harmonized" in out:
        h = out["applicants_harmonized"]
        ind = is_individual(h["psn_sector"])
        individual_ids |= set(h.loc[ind, "entity_id"]) | set(h.loc[ind, "pre_alias_entity_id"]) | set(h.loc[ind, "baseline_entity_id"])
    # PATSTAT person IDs of individuals: pseudonym in both files that have them; PSN and HAN IDs removed.
    person_ids = set()
    if "tls206_207_persons" in out:
        p = out["tls206_207_persons"]
        person_ids |= set(p.loc[is_individual(p["psn_sector"]) | (p["is_inventor"] & ~p["is_applicant"]), "person_id"])
    if "applicants_harmonized" in out:
        h = out["applicants_harmonized"]
        person_ids |= set(h.loc[is_individual(h["psn_sector"]), "person_id"])
    for name in ("tls206_207_persons", "applicants_harmonized"):
        if name in out:
            frame = out[name]
            hit = frame["person_id"].isin(person_ids)
            for col in ("psn_id", "han_id"):
                if col in frame:
                    frame[col] = frame[col].astype("object").where(~hit, None)
            frame["person_id"] = frame["person_id"].astype("object").where(~hit, frame["person_id"].map(pseudonym))
    individual_ids = {i for i in individual_ids if isinstance(i, str) and not i.startswith("GROUP:")}
    for frame in out.values():
        for col in ("entity_id", "pre_alias_entity_id", "baseline_entity_id"):
            if col in frame:
                frame[col] = frame[col].map(lambda v: pseudonym(v) if v in individual_ids else v)
    # Names follow the IDs: wherever an ID became a pseudonym, the name next to it does too.
    masked = lambda col: col.astype(str).str.startswith("INDIVIDUAL:")
    if "tls206_207_persons" in out:
        p = out["tls206_207_persons"]
        for col in ("person_name", "psn_name", "han_name"):
            if col in p:
                p.loc[masked(p["person_id"]), col] = p.loc[masked(p["person_id"]), "person_id"]
    if "applicants_harmonized" in out:
        h = out["applicants_harmonized"]
        hit = masked(h["entity_id"]) | masked(h["person_id"])
        h.loc[hit, "standardized_name"] = h.loc[hit, "entity_id"].where(masked(h.loc[hit, "entity_id"]), h.loc[hit, "person_id"])
    if "applicant_entities" in out:
        e = out["applicant_entities"]
        e.loc[masked(e["entity_id"]), "entity_name"] = e.loc[masked(e["entity_id"]), "entity_id"]
    return out


def example(series: pd.Series) -> str:
    s = series.dropna()
    s = s[s.astype(str).str.strip() != ""]
    if s.empty:
        return ""
    v = str(s.iloc[0]).replace("|", "/").replace("\n", " ")
    return f"`{v[:40]}{'…' if len(v) > 40 else ''}`"


def dictionary(cfg: dict, data: dict, sample: dict, n_families: int, seed: int) -> str:
    env = cfg["env"].lower()
    lines = [
        "# Data dictionary",
        "",
        f"Written by `data/make_sample.py` on {date.today():%d %b %Y} from the **{cfg['env']}** extraction "
        f"(config `{cfg['version']}`, PATSTAT {cfg.get('patstat_edition', '?')}). Row counts and the share of filled "
        "values are computed on the full data; the examples come from the sample.",
        "",
        f"**Where the data are.** The full files stay on TIP (bulk PATSTAT extracts are not committed): "
        f"`{cfg['paths']['extract_dir']}/{env}/` (written by `Step0/3-DataExtractionAndCleaning`) and "
        f"`{cfg['paths']['harmonization_dir']}/{env}/` (written by `Step0/3b-NameHarmonization`). "
        "They are the input of `python run_all.py`. The Step 0 queries that produce them are in `Step0/1b-DataPreparation` "
        "and `Step0/3-DataExtractionAndCleaning`.",
        "",
        f"**Sample.** `data/sample/` holds every row of these files that belongs to {n_families} random families "
        f"(seed {seed}), linked through families, applications and publications. Titles, abstracts and addresses are "
        "left out. The names and IDs of persons are replaced by a pseudonym (`INDIVIDUAL:<hash>`), consistently across "
        "files: inventors, and every applicant whose PATSTAT sector does not name an organisation (company, university, "
        "government, hospital). The sample shows the structure of the data; it does not reproduce the results.",
        "",
        "**Unit of analysis.** The DOCDB family (`docdb_family_id`), dated by its earliest priority year (`priority_year`). "
        "Applications are patents of invention only (`counting.ipr_type: PI`); citations are counted on EP publications.",
        "",
        "## Files",
        "",
        "| File | One row is | Rows (full) | In sample | Written by |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for name, (folder, row, by) in FILES.items():
        if name in data:
            n_sample = "text, not sampled" if name in TEXT_FILES else f"{len(sample.get(name, [])):,}"
            lines.append(f"| `{name}` | {row} | {len(data[name]):,} | {n_sample} | `{by}` |")
    for name, (folder, row, by) in FILES.items():
        if name not in data:
            continue
        df = data[name]
        ext = "csv" if folder == "harmonization" else "parquet"
        lines += ["", f"## `{name}.{ext}`", "", f"One row is {row}. Written by `{by}`.", "",
                  "| Column | Type | Filled | Example | Meaning |", "| --- | --- | ---: | --- | --- |"]
        src = sample.get(name, pd.DataFrame())
        for col in df.columns:
            filled = df[col].notna() & (df[col].astype(str).str.strip() != "")
            ex = "" if (col in DROP_COLUMNS or name in TEXT_FILES or col not in src) else example(src[col])
            meaning = COLUMNS.get(col, "**(add a description)**")
            lines.append(f"| `{col}` | {df[col].dtype} | {filled.mean():.0%} | {ex} | {meaning} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--families", type=int, default=100, help="families in the sample (default 100)")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    cfg = yaml.safe_load((ROOT / "config" / "sector.yaml").read_text(encoding="utf-8"))
    env = cfg["env"].lower()
    folders = {"extract": Path(cfg["paths"]["extract_dir"]).expanduser() / env,
               "harmonization": Path(cfg["paths"]["harmonization_dir"]).expanduser() / env}
    data, missing = {}, []
    for name, (folder, _, _) in FILES.items():
        parquet, csv = folders[folder] / f"{name}.parquet", folders[folder] / f"{name}.csv"
        if folder == "harmonization" and csv.is_file():
            data[name] = pd.read_csv(csv, low_memory=False)
        elif parquet.is_file():
            data[name] = pd.read_parquet(parquet)
        else:
            missing.append(name)
    if "families" not in data or "tls201_appln" not in data:
        raise SystemExit(f"Extracts not found in {folders['extract']}: run Step0/3 for env {cfg['env']} first.")
    if missing:
        print("Not found (left out of the dictionary):", ", ".join(missing))

    sample = build_sample(data, args.families, args.seed)
    (OUT / "sample").mkdir(parents=True, exist_ok=True)
    for name, df in sample.items():
        df.to_csv(OUT / "sample" / f"{name}.csv", index=False)
    (OUT / "DATA_DICTIONARY.md").write_text(dictionary(cfg, data, sample, args.families, args.seed), encoding="utf-8")
    print(f"Sample: {len(sample)} files, {sum(len(d) for d in sample.values()):,} rows -> {OUT / 'sample'}")
    print(f"Dictionary -> {OUT / 'DATA_DICTIONARY.md'}")
    undocumented = sorted({c for d in data.values() for c in d.columns} - set(COLUMNS))
    if undocumented:
        print("Columns without a description (marked in the dictionary):", ", ".join(undocumented))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
