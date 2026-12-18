"""Load indicator functions straight from the committed notebooks, so the tests check the code we run.

Only the requested `def` blocks are executed (not the rest of the cell), in a namespace with numpy as np,
pandas as pd and the notebook globals a function needs (passed as keyword arguments, e.g. RRF_C=3).
If a function is renamed or removed in its notebook, the test fails with a clear message.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _code_cells(notebook: Path):
    for cell in json.loads(notebook.read_text(encoding="utf-8"))["cells"]:
        if cell["cell_type"] == "code":
            # IPython magics (%pip, !ls) are not Python: comment them out before parsing.
            yield "\n".join("#" + line if line.lstrip().startswith(("%", "!")) else line
                            for line in "".join(cell["source"]).splitlines())


def load(notebook: str, *names: str, **notebook_globals) -> SimpleNamespace:
    """Return the functions `names` defined at top level in `notebook` (path relative to the repo)."""
    path = ROOT / notebook
    namespace = {"np": np, "pd": pd, **notebook_globals}
    found = {}
    for source in _code_cells(path):
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                found[node.name] = ast.get_source_segment(source, node)   # the last definition wins, as in Jupyter
    missing = [n for n in names if n not in found]
    if missing:
        raise LookupError(f"{notebook}: no function {', '.join(missing)} (renamed or removed?)")
    for name in names:
        exec(compile(found[name], f"{notebook}::{name}", "exec"), namespace)
    return SimpleNamespace(**{name: namespace[name] for name in names})
