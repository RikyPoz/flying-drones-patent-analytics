#!/usr/bin/env python3
"""Reproduce every number and figure of the deck from the cleaned extracts, with one command.

    python run_all.py                # applicant harmonization + Steps 1-6, in order
    python run_all.py --list         # show the plan and check the inputs, run nothing
    python run_all.py --from step4   # resume after a failure (earlier outputs are reused)
    python run_all.py --only step5   # one stage

Where: on TIP, from the repository folder, after Step 0 has written the cleaned extracts for
the `env` of config/sector.yaml. Steps 1-4 still query PATSTAT (citations, firm size, first
patent year) and cache the answers next to their outputs, so the TIP environment is needed.

What it does: each notebook runs in a fresh kernel (papermill), from its own folder, in the
order below, and is saved in place with its new outputs (use --output-dir to leave the
committed notebooks untouched). Settings come only from config/sector.yaml. A record of the
run (commit, config version, time per notebook) goes to outputs/run_all_log.json.

Not included: the Step 0 retrieval (query, SBERT scoring on Colab, LLM validation) and the
extraction itself. They need PATSTAT extraction, Colab and API keys; the queries are in Step0/.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config" / "sector.yaml"
LOG_FILE = ROOT / "outputs" / "run_all_log.json"

# Dependency order (README, "Reproducing the analysis"). Names accepted by --from/--to/--only.
STAGES = [
    ("harmonization", "Step 0 · applicant name harmonization", ["Step0/3b-NameHarmonization.ipynb"]),
    ("step1", "Step 1 · sector landscape, fading and secrecy",
     ["Step1/1-GeneralDescription.ipynb", "Step1/1b-FadingAndSecrecy.ipynb"]),
    ("step2", "Step 2 · competitive landscape, firms to score", ["Step2/1-CompetitiveLandscape.ipynb"]),
    ("step3", "Step 3 · present value score (+ core-only robustness, reruns Step 3 twice)",
     ["Step3/1-PresentValueScore.ipynb", "Step3/2-RobustnessCore.ipynb"]),
    ("step4", "Step 4 · future value score and evaluation",
     ["Step4/1-FutureScore.ipynb", "Step4/2-NewIngredients.ipynb",
      "Step4/3-Evaluation.ipynb", "Step4/4-FirmModel.ipynb"]),
    ("step5", "Step 5 · Magic Quadrant", ["Step5/1-MagicQuadrant.ipynb"]),
    ("step6", "Step 6 · acquirer-target overlap", ["Step6/1-Overlap.ipynb"]),
]
ALIASES = {"0": "harmonization", "3b": "harmonization", **{str(i): f"step{i}" for i in range(1, 7)}}

# The cleaned extracts (output of Step0/3-DataExtractionAndCleaning) that the notebooks read.
EXTRACTS = ["families.parquet", "tls201_appln.parquet", "tls206_207_persons.parquet", "tls224_cpc.parquet",
            "tls211_publications.parquet", "tls212_backward.parquet", "family_abstract_en.parquet"]
HARMONIZED = ["family_applicant_links.csv", "applicant_entities.csv", "applicants_harmonized.csv"]


def stage_index(name: str) -> int:
    key = ALIASES.get(name.lower().replace(" ", ""), name.lower())
    for i, (stage, _, _) in enumerate(STAGES):
        if stage == key:
            return i
    sys.exit(f"Unknown stage '{name}'. Use one of: {', '.join(s for s, _, _ in STAGES)} (or 0-6).")


def data_dirs(cfg: dict) -> dict:
    """Where each stage writes its tables and figures (same rules as the notebooks)."""
    env, paths = cfg["env"].lower(), cfg["paths"]
    step4 = Path(paths["step4_dir"])
    return {
        "harmonization": Path(paths["harmonization_dir"]).expanduser() / env,
        "step1": ROOT / "Step1" / "outputs" / env,
        "step2": Path(paths["step2_dir"]) / env,
        "step3": Path(paths["step3_dir"]) / env,
        "step4": step4 / env,
        "step5": Path(paths.get("step5_dir", step4.parent / "step5")) / env,
        "step6": Path(paths.get("step6_dir", step4.parent / "step6")) / env,
    }


def check_inputs(cfg: dict, stages: list[str]) -> list[str]:
    """Missing input files for a run of these stages (empty list = all there)."""
    extract_dir = Path(cfg["paths"]["extract_dir"]).expanduser() / cfg["env"].lower()
    needed = [extract_dir / f for f in EXTRACTS]
    if "step2" in stages:                                                # Step 2 counts the selected families
        needed.append(Path(cfg["paths"]["df_selected"]).expanduser())
    if stages[0] != "harmonization":                                     # resuming: 3b outputs must exist
        needed += [data_dirs(cfg)["harmonization"] / f for f in HARMONIZED]
    return [str(p) for p in needed if not p.is_file()]


def describe_extracts(cfg: dict) -> tuple[str, str | None]:
    """One line on the extraction in use (size, date), and a problem if it predates the final pipeline."""
    import pandas as pd
    path = Path(cfg["paths"]["extract_dir"]).expanduser() / cfg["env"].lower() / "families.parquet"
    families = pd.read_parquet(path)
    date = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
    core = f", {int(families['core'].sum()):,} core" if "core" in families else ""
    line = f"Extracts: {families['docdb_family_id'].nunique():,} families{core}, written {date} ({path.parent})"
    missing = [c for c in ("docdb_family_id", "priority_year", "core") if c not in families]
    problem = (f"families.parquet has no column {', '.join(missing)}: this extraction is older than the current "
               "Step0/3 (the core flag was added in December). Use the final extracts of this env.") if missing else None
    return line, problem


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def write_log(record: dict) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(record, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run harmonization and Steps 1-6 from the cleaned extracts.")
    parser.add_argument("--list", action="store_true", help="show the plan and check the inputs, run nothing")
    parser.add_argument("--from", dest="start", default=STAGES[0][0], help="first stage to run (default: harmonization)")
    parser.add_argument("--to", dest="stop", default=STAGES[-1][0], help="last stage to run (default: step6)")
    parser.add_argument("--only", help="run a single stage (same as --from X --to X)")
    parser.add_argument("--output-dir", type=Path,
                        help="save executed notebooks under this folder instead of overwriting them in the repo")
    parser.add_argument("--kernel", help="Jupyter kernel name (default: the one saved in each notebook, python3)")
    args = parser.parse_args()
    if args.output_dir:
        args.output_dir = args.output_dir.expanduser().resolve()

    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    first, last = (stage_index(args.only),) * 2 if args.only else (stage_index(args.start), stage_index(args.stop))
    if first > last:
        sys.exit("--from comes after --to in the pipeline order.")
    plan = STAGES[first:last + 1]
    notebooks = [nb for _, _, nbs in plan for nb in nbs]

    commit, dirty = git("rev-parse", "--short", "HEAD") or "unknown", bool(git("status", "--porcelain"))
    print(f"Config {cfg['version']} | env {cfg['env']} | PATSTAT {cfg.get('patstat_edition', '?')} | "
          f"commit {commit}{' (uncommitted changes)' if dirty else ''}")
    print("Notebooks saved", f"under {args.output_dir}" if args.output_dir else "in place (git diff shows what changed)")
    for i, (stage, title, nbs) in enumerate(plan, 1):
        print(f"  {i}. {stage:<13} {title}")
        for nb in nbs:
            print(f"       {nb}")

    missing = check_inputs(cfg, [s for s, _, _ in plan]) + [nb for nb in notebooks if not (ROOT / nb).is_file()]
    if missing:
        print(f"\nMissing inputs for env {cfg['env']} (Step0/3 writes the extracts, Step0/3b the harmonization files):")
        print("\n".join(f"  - {m}" for m in missing))
        return 1
    extracts, problem = describe_extracts(cfg)
    print(extracts)
    if problem:
        print(f"\nStopped before running anything: {problem}")
        return 1
    print("Inputs: all cleaned extracts found. Check that the numbers above match the deck.")
    if args.list:
        return 0

    try:
        import papermill as pm
    except ImportError:
        sys.exit("papermill is missing: python -m pip install -r requirements.txt")

    record = {"started": datetime.now().isoformat(timespec="seconds"), "commit": git("rev-parse", "HEAD"),
              "uncommitted_changes": dirty, "config_version": cfg["version"], "env": cfg["env"],
              "patstat_edition": cfg.get("patstat_edition"), "extracts": extracts,
              "output_dir": str(args.output_dir or "in place"),
              "notebooks": []}
    t_run = time.time()
    for n, nb in enumerate(notebooks, 1):
        src = ROOT / nb
        out = (args.output_dir / nb) if args.output_dir else src
        out.parent.mkdir(parents=True, exist_ok=True)
        print(f"\n[{n}/{len(notebooks)}] {nb}", flush=True)
        t0 = time.time()
        entry = {"notebook": nb, "output": str(out)}
        try:
            pm.execute_notebook(str(src), str(out), cwd=str(src.parent), kernel_name=args.kernel,
                                progress_bar=False, start_timeout=300, request_save_on_cell_execute=True)
        except BaseException as err:  # noqa: BLE001  (also Ctrl+C: log it, then stop)
            entry.update(status="failed", seconds=round(time.time() - t0), error=f"{type(err).__name__}: {err}"[:2000])
            record["notebooks"].append(entry)
            record.update(finished=datetime.now().isoformat(timespec="seconds"), status="failed")
            write_log(record)
            stage = next(s for s, _, nbs in plan if nb in nbs)
            print(f"  FAILED after {(time.time() - t0) / 60:.1f} min")
            if isinstance(err, pm.PapermillExecutionError):
                print(f"  cell [{err.exec_count}] raised {err.ename}: {err.evalue}")
            else:
                print(f"  {type(err).__name__}: {err}")
            print(f"  The executed notebook, with the error, is {out}")
            if not args.output_dir:
                print(f"  To get the committed version back: git checkout -- {nb}")
            print(f"  To go on from this stage (after fixing it): python run_all.py --from {stage}")
            return 1
        entry.update(status="ok", seconds=round(time.time() - t0))
        record["notebooks"].append(entry)
        print(f"  done in {entry['seconds'] / 60:.1f} min", flush=True)

    record.update(finished=datetime.now().isoformat(timespec="seconds"), status="ok")
    write_log(record)
    print(f"\n{len(notebooks)} notebook{'s' * (len(notebooks) != 1)} ran in {(time.time() - t_run) / 60:.1f} min. "
          "Tables and figures:")
    dirs = data_dirs(cfg)
    for stage, _, _ in plan:
        print(f"  {stage:<13} {dirs[stage]}")
    print(f"Run record: {LOG_FILE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
