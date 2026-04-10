"""
ch4_logic.py — Chapter 4: Builtin Fixtures
Core implementations designed to exercise every Chapter 4 builtin fixture:

  tmpdir / tmp_path  ← file I/O functions (read/write JSON, CSV)
  pytestconfig       ← config-aware behaviour
  cache              ← timing / session-level data
  capsys             ← functions that write to stdout / stderr
  monkeypatch        ← environment-dependent code (home dir, env vars)
  recwarn            ← deprecation-warning functions
"""

from __future__ import annotations

import json
import os
import sys
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. File I/O helpers — target for tmpdir / tmp_path tests
# ---------------------------------------------------------------------------

def write_json(path: Path, data: Any) -> None:
    """Serialise *data* as JSON to *path* (creates file if absent)."""
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    """Deserialise JSON from *path*.

    Raises:
        FileNotFoundError: if the path does not exist.
        json.JSONDecodeError: if the file is not valid JSON.
    """
    if not path.exists():
        raise FileNotFoundError(f"No such file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    """Write a list of flat dicts to a CSV file (header inferred from first row)."""
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    headers = list(rows[0].keys())
    lines = [",".join(headers)]
    for row in rows:
        lines.append(",".join(str(row.get(h, "")) for h in headers))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_csv(path: Path) -> List[Dict[str, str]]:
    """Read a CSV file into a list of dicts (all values are strings)."""
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    lines = text.splitlines()
    headers = lines[0].split(",")
    return [dict(zip(headers, line.split(","))) for line in lines[1:]]


def append_to_log(path: Path, message: str) -> None:
    """Append a single message line to a log file."""
    with path.open("a", encoding="utf-8") as fh:
        fh.write(message + "\n")


def count_log_entries(path: Path) -> int:
    """Return the number of non-empty lines in a log file."""
    if not path.exists():
        return 0
    return sum(1 for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip())


# ---------------------------------------------------------------------------
# 2. User preferences — target for monkeypatch tests
# ---------------------------------------------------------------------------

DEFAULT_PREFS: Dict[str, Any] = {
    "theme": "dark",
    "language": "en",
    "notifications": True,
}


def get_prefs_path() -> Path:
    """Return the path to the user prefs file (~/.app_prefs.json)."""
    return Path(os.path.expanduser("~")) / ".app_prefs.json"


def read_prefs() -> Dict[str, Any]:
    """Read preferences from the user's home directory.

    Returns DEFAULT_PREFS if the file doesn't exist.
    """
    path = get_prefs_path()
    if not path.exists():
        return dict(DEFAULT_PREFS)
    return json.loads(path.read_text(encoding="utf-8"))


def write_prefs(prefs: Dict[str, Any]) -> None:
    """Write preferences to the user's home directory."""
    path = get_prefs_path()
    path.write_text(json.dumps(prefs, indent=2), encoding="utf-8")


def write_default_prefs() -> None:
    """Write DEFAULT_PREFS to the user's home directory."""
    write_prefs(DEFAULT_PREFS)


def get_env_setting(key: str, default: str = "") -> str:
    """Read a runtime setting from an environment variable."""
    return os.environ.get(key, default)


def is_debug_mode() -> bool:
    """Return True if APP_DEBUG env var is set to '1' or 'true' (case-insensitive)."""
    val = os.environ.get("APP_DEBUG", "").strip().lower()
    return val in ("1", "true", "yes")


# ---------------------------------------------------------------------------
# 3. Output functions — target for capsys tests
# ---------------------------------------------------------------------------

def greet(name: str) -> None:
    """Print a greeting to stdout."""
    print(f"Hello, {name}!")


def warn_stderr(message: str) -> None:
    """Write a warning line to stderr."""
    print(f"WARNING: {message}", file=sys.stderr)


def report_summary(items: List[str]) -> None:
    """Print a multi-line summary to stdout."""
    print(f"Summary ({len(items)} items):")
    for item in items:
        print(f"  - {item}")


# ---------------------------------------------------------------------------
# 4. Deprecated functions — target for recwarn tests
# ---------------------------------------------------------------------------

def legacy_add(a: float, b: float) -> float:
    """Add two numbers.

    .. deprecated::
        Use the built-in ``+`` operator instead.
    """
    warnings.warn(
        "legacy_add() is deprecated; use the + operator directly.",
        DeprecationWarning,
        stacklevel=2,
    )
    return a + b


def legacy_format_name(first: str, last: str) -> str:
    """Format a full name as 'Last, First'.

    .. deprecated::
        Use f-strings directly.
    """
    warnings.warn(
        "legacy_format_name() will be removed in v2.0; use f-strings.",
        PendingDeprecationWarning,
        stacklevel=2,
    )
    return f"{last}, {first}"


# ---------------------------------------------------------------------------
# 5. Floating-point helpers — target for pytest.approx tests in cache section
# ---------------------------------------------------------------------------

def add_floats(x: float, y: float) -> float:
    """Return the sum of two floats (demonstrates approx() necessity)."""
    return x + y


def weighted_average(values: List[float], weights: List[float]) -> float:
    """Return the weighted average of values.

    Raises:
        ValueError: if lengths differ or weights sum to zero.
    """
    if len(values) != len(weights):
        raise ValueError("values and weights must have the same length")
    total_weight = sum(weights)
    if total_weight == 0:
        raise ValueError("weights must not all be zero")
    return sum(v * w for v, w in zip(values, weights)) / total_weight


# ---------------------------------------------------------------------------
# 6. Session-data helpers — used with cache fixture
# ---------------------------------------------------------------------------

class TestTimer:
    """Accumulate per-test durations; serialisable to/from a plain dict."""

    def __init__(self, data: Optional[Dict[str, float]] = None) -> None:
        self._data: Dict[str, float] = data or {}

    def record(self, node_id: str, duration: float) -> None:
        self._data[node_id] = duration

    def get(self, node_id: str) -> Optional[float]:
        return self._data.get(node_id)

    def to_dict(self) -> Dict[str, float]:
        return dict(self._data)

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> "TestTimer":
        return cls(data)

    def is_regression(self, node_id: str, current: float, factor: float = 2.0) -> bool:
        """Return True if *current* is more than *factor* × the recorded duration."""
        last = self.get(node_id)
        if last is None:
            return False
        return current > last * factor
