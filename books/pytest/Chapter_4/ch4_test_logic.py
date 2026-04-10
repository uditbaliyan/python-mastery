"""
ch4_test_logic.py — Chapter 4: Builtin Fixtures
Pytest test suite demonstrating every Chapter 4 builtin fixture:

  tmp_path / tmp_path_factory  — file I/O at function & session scope
  pytestconfig                 — reading config & command-line options
  cache                        — cross-session data persistence
  capsys                       — capturing stdout / stderr
  monkeypatch                  — patching env vars, attributes, dict items
  recwarn / pytest.warns()     — inspecting warnings

Run examples
------------
pytest ch4_test_logic.py -v
pytest ch4_test_logic.py -v --setup-show
pytest ch4_test_logic.py -v -k "tmp_path"
pytest ch4_test_logic.py -v -k "capsys"
pytest ch4_test_logic.py -v -k "monkeypatch"
pytest ch4_test_logic.py -v -k "recwarn"
pytest ch4_test_logic.py -v --cache-show
pytest ch4_test_logic.py -v --cache-clear
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Iterator

import pytest

from ch4_logic import (
    DEFAULT_PREFS,
    TestTimer,
    add_floats,
    append_to_log,
    count_log_entries,
    get_env_setting,
    greet,
    is_debug_mode,
    legacy_add,
    legacy_format_name,
    read_csv,
    read_json,
    read_prefs,
    report_summary,
    warn_stderr,
    weighted_average,
    write_csv,
    write_default_prefs,
    write_json,
    write_prefs,
)


# ===========================================================================
# 1. tmp_path — function-scope temporary directory (modern pytest API)
# ===========================================================================

def test_write_and_read_json(tmp_path: Path):
    """tmp_path: write JSON to a temp file and read it back."""
    data = {"name": "pytest", "version": 4}
    target = tmp_path / "config.json"
    write_json(target, data)
    assert target.exists()
    result = read_json(target)
    assert result == data


def test_read_json_missing_file(tmp_path: Path):
    """tmp_path: reading a non-existent file should raise FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        read_json(tmp_path / "ghost.json")


def test_write_and_read_csv(tmp_path: Path):
    """tmp_path: write CSV rows and read them back as dicts."""
    rows = [
        {"name": "alice", "score": "95"},
        {"name": "bob", "score": "87"},
    ]
    target = tmp_path / "scores.csv"
    write_csv(target, rows)
    result = read_csv(target)
    assert len(result) == 2
    assert result[0]["name"] == "alice"
    assert result[1]["score"] == "87"


def test_write_empty_csv(tmp_path: Path):
    """tmp_path: writing an empty list produces an empty file."""
    target = tmp_path / "empty.csv"
    write_csv(target, [])
    assert read_csv(target) == []


def test_append_to_log(tmp_path: Path):
    """tmp_path: append multiple lines and count them."""
    log = tmp_path / "app.log"
    append_to_log(log, "started")
    append_to_log(log, "processed 42 records")
    append_to_log(log, "finished")
    assert count_log_entries(log) == 3


def test_log_count_missing_file(tmp_path: Path):
    """tmp_path: count_log_entries should return 0 for non-existent file."""
    assert count_log_entries(tmp_path / "nothing.log") == 0


def test_tmp_path_isolation(tmp_path: Path):
    """Each test receives a UNIQUE tmp_path — never shared with other tests."""
    marker = tmp_path / "unique.txt"
    marker.write_text("test was here", encoding="utf-8")
    assert marker.read_text(encoding="utf-8") == "test was here"
    # The next test that runs gets a completely different directory


# ===========================================================================
# 2. tmp_path_factory — session-scope shared temp directory
# ===========================================================================

@pytest.fixture(scope="session")
def shared_data_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Create a shared temp directory once for the entire session.

    Simulates a shared JSON data file used by multiple tests.
    """
    base = tmp_path_factory.mktemp("shared_data")
    authors = {
        "Ned": {"city": "Boston"},
        "Brian": {"city": "Portland"},
        "Luciano": {"city": "São Paulo"},
    }
    write_json(base / "authors.json", authors)
    return base


def test_author_in_portland(shared_data_dir: Path):
    """tmp_path_factory: reads data from the shared session-scoped directory."""
    data = read_json(shared_data_dir / "authors.json")
    assert data["Brian"]["city"] == "Portland"


def test_all_authors_have_cities(shared_data_dir: Path):
    """tmp_path_factory: same file, different assertion — no duplication."""
    data = read_json(shared_data_dir / "authors.json")
    for name, info in data.items():
        assert len(info["city"]) > 0


# ===========================================================================
# 3. pytestconfig — reading configuration and options
# ===========================================================================

def test_pytestconfig_rootdir(pytestconfig):
    """pytestconfig: rootdir should be a non-empty Path-like object."""
    rootdir = pytestconfig.rootdir
    assert str(rootdir) != ""


def test_pytestconfig_verbose(pytestconfig):
    """pytestconfig: verbose option is an integer (0 = quiet, 1+ = verbose)."""
    verbose = pytestconfig.getoption("verbose")
    assert isinstance(verbose, int)


def test_pytestconfig_tb_style(pytestconfig):
    """pytestconfig: traceback style is always a non-empty string."""
    style = pytestconfig.getoption("tbstyle")
    assert isinstance(style, str)
    assert len(style) > 0


@pytest.fixture()
def tb_style(pytestconfig):
    """Wrap a pytestconfig option in a named fixture for clean test signatures."""
    return pytestconfig.getoption("tbstyle")


def test_tb_style_via_fixture(tb_style: str):
    """pytestconfig: access options through a dedicated fixture."""
    assert isinstance(tb_style, str)


# ===========================================================================
# 4. cache — cross-session data persistence
# ===========================================================================

def test_cache_set_and_get(cache):
    """cache: write a value and read it back within the same session."""
    cache.set("ch4/test_key", {"runs": 1, "status": "ok"})
    result = cache.get("ch4/test_key", None)
    assert result == {"runs": 1, "status": "ok"}


def test_cache_default_on_missing(cache):
    """cache: get() returns the default when the key doesn't exist."""
    result = cache.get("ch4/nonexistent_key", "fallback")
    assert result == "fallback"


def test_timer_regression_detection():
    """TestTimer: is_regression() should detect timing regressions."""
    timer = TestTimer({"mytest": 0.5})
    assert not timer.is_regression("mytest", 0.8)    # 0.8 < 0.5 * 2 = 1.0 → OK
    assert timer.is_regression("mytest", 1.2)         # 1.2 > 0.5 * 2 = 1.0 → regression


def test_timer_no_baseline():
    """TestTimer: no regression possible when there is no previous recording."""
    timer = TestTimer()
    assert not timer.is_regression("new_test", 99.9)


def test_timer_roundtrip():
    """TestTimer: to_dict / from_dict should preserve all data."""
    t1 = TestTimer()
    t1.record("test_a", 0.123)
    t1.record("test_b", 0.456)
    t2 = TestTimer.from_dict(t1.to_dict())
    assert t2.get("test_a") == pytest.approx(0.123)
    assert t2.get("test_b") == pytest.approx(0.456)


# autouse cache-based duration fixture — mirrors the book's check_duration
@pytest.fixture(scope="session")
def duration_cache(request):
    """Session-scope: load previous durations once; save them at the end."""
    key = "ch4/testdurations"
    last = request.config.cache.get(key, {})
    current: dict = {}
    yield {"last": last, "current": current}
    request.config.cache.set(key, current)


@pytest.fixture(autouse=True)
def record_duration(request, duration_cache):
    """autouse: measure and store duration for every test."""
    start = time.monotonic()
    yield
    elapsed = time.monotonic() - start
    duration_cache["current"][request.node.nodeid] = elapsed


# ===========================================================================
# 5. capsys — capturing stdout and stderr
# ===========================================================================

def test_greet_stdout(capsys):
    """capsys: greet() should write a greeting line to stdout."""
    greet("Earthling")
    out, err = capsys.readouterr()
    assert out == "Hello, Earthling!\n"
    assert err == ""


def test_greet_multiple_calls(capsys):
    """capsys: readouterr() accumulates output between calls."""
    greet("Alice")
    greet("Bob")
    out, _ = capsys.readouterr()
    assert "Hello, Alice!" in out
    assert "Hello, Bob!" in out


def test_warn_stderr(capsys):
    """capsys: warn_stderr() should write to stderr, not stdout."""
    warn_stderr("disk almost full")
    out, err = capsys.readouterr()
    assert out == ""
    assert "disk almost full" in err
    assert "WARNING:" in err


def test_report_summary_lines(capsys):
    """capsys: report_summary() should print header + one line per item."""
    items = ["apples", "bananas", "cherries"]
    report_summary(items)
    out, _ = capsys.readouterr()
    assert "Summary (3 items)" in out
    for item in items:
        assert item in out


def test_capsys_readouterr_resets_buffer(capsys):
    """capsys: readouterr() resets the buffer each time it's called."""
    greet("first")
    capsys.readouterr()          # consume and discard
    greet("second")
    out, _ = capsys.readouterr()
    assert "second" in out
    assert "first" not in out   # already consumed


def test_capsys_disabled(capsys):
    """capsys.disabled(): output inside the block bypasses capture."""
    with capsys.disabled():
        # This line always reaches the terminal (even without -s)
        print("\n[capsys.disabled] this always prints")
    # Normal print — only visible with pytest -s
    print("normal captured print")
    out, _ = capsys.readouterr()
    # Only the second print is captured
    assert "normal captured print" in out
    assert "capsys.disabled" not in out


# ===========================================================================
# 6. monkeypatch — patching env vars, attributes, dict items, functions
# ===========================================================================

# 6a. setenv / delenv
def test_get_env_setting_default(monkeypatch):
    """monkeypatch: when env var absent, default is returned."""
    monkeypatch.delenv("APP_SETTING", raising=False)
    assert get_env_setting("APP_SETTING", "fallback") == "fallback"


def test_get_env_setting_patched(monkeypatch):
    """monkeypatch.setenv: env var set for this test only."""
    monkeypatch.setenv("APP_SETTING", "production")
    assert get_env_setting("APP_SETTING") == "production"


def test_debug_mode_off_by_default(monkeypatch):
    """monkeypatch: APP_DEBUG absent → is_debug_mode() is False."""
    monkeypatch.delenv("APP_DEBUG", raising=False)
    assert is_debug_mode() is False


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "yes", "YES"])
def test_debug_mode_enabled(monkeypatch, value: str):
    """monkeypatch.setenv: multiple truthy values all enable debug mode."""
    monkeypatch.setenv("APP_DEBUG", value)
    assert is_debug_mode() is True


# 6b. setattr — patch os.path.expanduser (mirrors cheese.py in the book)
def test_write_default_prefs_safe(tmp_path: Path, monkeypatch):
    """monkeypatch.setattr: redirect ~ to tmp_path so we never touch HOME."""
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    monkeypatch.setattr(
        "ch4_logic.os.path.expanduser",
        lambda x: x.replace("~", str(fake_home)),
    )
    write_default_prefs()
    prefs_file = fake_home / ".app_prefs.json"
    assert prefs_file.exists()
    data = json.loads(prefs_file.read_text(encoding="utf-8"))
    assert data == DEFAULT_PREFS


def test_read_prefs_uses_default_when_missing(tmp_path: Path, monkeypatch):
    """monkeypatch.setattr: fresh home dir → read_prefs returns DEFAULT_PREFS."""
    fake_home = tmp_path / "fresh_home"
    fake_home.mkdir()
    monkeypatch.setattr(
        "ch4_logic.os.path.expanduser",
        lambda x: x.replace("~", str(fake_home)),
    )
    result = read_prefs()
    assert result == DEFAULT_PREFS


# 6c. setitem — patch a dictionary directly
def test_patching_default_prefs_dict(tmp_path: Path, monkeypatch):
    """monkeypatch.setitem: change DEFAULT_PREFS for this test only."""
    import ch4_logic

    fake_home = tmp_path / "patched_home"
    fake_home.mkdir()
    monkeypatch.setattr(
        "ch4_logic.os.path.expanduser",
        lambda x: x.replace("~", str(fake_home)),
    )
    monkeypatch.setitem(ch4_logic.DEFAULT_PREFS, "theme", "light")
    write_default_prefs()
    result = read_prefs()
    assert result["theme"] == "light"
    # After the test, DEFAULT_PREFS["theme"] is restored to "dark"


# 6d. chdir — change working directory safely
def test_chdir_creates_file_in_tmp(tmp_path: Path, monkeypatch):
    """monkeypatch.chdir: relative file paths resolve inside tmp_path."""
    monkeypatch.chdir(tmp_path)
    path = Path("relative_output.txt")
    path.write_text("created in tmp", encoding="utf-8")
    assert (tmp_path / "relative_output.txt").read_text(encoding="utf-8") == "created in tmp"


# ===========================================================================
# 7. recwarn and pytest.warns() — inspecting warnings
# ===========================================================================

def test_legacy_add_warns(recwarn):
    """recwarn: legacy_add() should issue exactly one DeprecationWarning."""
    result = legacy_add(1, 2)
    assert result == 3
    assert len(recwarn) == 1
    w = recwarn.pop(DeprecationWarning)
    assert "deprecated" in str(w.message).lower()


def test_legacy_format_name_warns(recwarn):
    """recwarn: legacy_format_name() issues a PendingDeprecationWarning."""
    result = legacy_format_name("Brian", "Okken")
    assert result == "Okken, Brian"
    assert len(recwarn) == 1
    w = recwarn.pop(PendingDeprecationWarning)
    assert "v2.0" in str(w.message)


def test_recwarn_clear():
    """recwarn.clear(): warnings emitted before clear() are discarded."""
    with pytest.warns(DeprecationWarning):
        legacy_add(1, 1)   # warning consumed by pytest.warns context


def test_legacy_add_warns_context_manager():
    """pytest.warns(): elegant way to scope exactly which code is tested."""
    with pytest.warns(DeprecationWarning, match="deprecated"):
        result = legacy_add(5, 3)
    assert result == 8


def test_legacy_format_name_warns_context_manager():
    """pytest.warns(): check warning message with match= regex."""
    with pytest.warns(PendingDeprecationWarning, match="v2.0"):
        name = legacy_format_name("Luciano", "Ramalho")
    assert name == "Ramalho, Luciano"


# ===========================================================================
# 8. pytest.approx — floating-point equality (featured in cache section)
# ===========================================================================

@pytest.mark.parametrize("x, y, expected", [
    (1.01, 2.01, 3.02),
    (0.1, 0.2, 0.3),         # classic float trap
    (1.23, 3.21, 4.44),
])
def test_add_floats_approx(x: float, y: float, expected: float):
    """pytest.approx: floating-point sums require tolerance-aware comparison."""
    assert add_floats(x, y) == pytest.approx(expected)


def test_weighted_average():
    """pytest.approx: weighted average with unequal weights."""
    result = weighted_average([10.0, 20.0, 30.0], [1.0, 2.0,3.0])
    assert result == pytest.approx((10 + 40 + 90) / 6)


def test_weighted_average_raises_on_mismatched_lengths():
    """weighted_average() raises ValueError when lengths differ."""
    with pytest.raises(ValueError, match="same length"):
        weighted_average([1.0, 2.0], [1.0])


def test_weighted_average_raises_on_zero_weights():
    """weighted_average() raises ValueError when all weights are zero."""
    with pytest.raises(ValueError, match="not all be zero"):
        weighted_average([1.0, 2.0], [0.0, 0.0])


# ===========================================================================
# INTENTIONALLY FAILING TEST (commented out)
# Uncomment to see how capsys + monkeypatch failures look in the report.
# ===========================================================================

# def test_intentional_capsys_fail(capsys):
#     """
#     Demonstrates a failing capsys assertion.
#     greet() outputs 'Hello, World!' but we assert the wrong string.
#     """
#     greet("World")
#     out, _ = capsys.readouterr()
#     assert out == "Goodbye, World!\n"   # intentionally wrong
