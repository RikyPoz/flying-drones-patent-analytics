import sys
from pathlib import Path

# Make `Step2.competition`, `Step2.subfields` and `tests.notebook_functions` importable from any folder.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
