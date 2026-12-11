"""`scripts/factory_status.py` loaded as a module, for tests that call its functions directly (core spec 466).

Standard library only.
"""

from __future__ import annotations

from importlib import util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "factory_status.py"


def load_status():
    """The script as a module (a fresh one per call), for the functions a subprocess cannot reach."""
    spec = util.spec_from_file_location("factory_status_under_test", SCRIPT)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
