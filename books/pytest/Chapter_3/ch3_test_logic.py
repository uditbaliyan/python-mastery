"""
ch3_test_logic.py — Chapter 3: pytest Fixtures
Pytest test suite demonstrating every Chapter 3 concept:

  • Basic fixture: data return + setup/teardown with yield
  • conftest.py-style sharing (demonstrated via module-level fixtures here)
  • Fixture chaining (fixtures depending on fixtures)
  • Fixture scope: function / class / module / session
  • autouse fixtures
  • usefixtures on a class
  • Fixture renaming via name=
  • Parametrized fixtures with params=, ids= list, ids= function
  • ERROR vs FAIL distinction (fixture failure vs test failure)

Run examples
------------
pytest ch3_test_logic.py -v
pytest ch3_test_logic.py -v --setup-show        # watch setup/teardown
pytest ch3_test_logic.py -v -k "scope"
pytest ch3_test_logic.py -v -k "parametrize"
pytest ch3_test_logic.py -v --fixtures          # list all available fixtures
"""

from __future__ import annotations

import time
from typing import Iterator

import pytest

from ch3_logic import (
    BACKENDS,
    DictBackend,
    ExpensiveResource,
    ListBackend,
    Task,
    TaskStore,
    bulk_add,
    equivalent,
    find_by_owner,
    tasks_summary,
)


# ===========================================================================
# conftest.py-equivalent fixtures (would normally live in conftest.py)
# ===========================================================================

# ---------------------------------------------------------------------------
# Session-scope: one expensive resource for the entire test run
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def session_resource() -> Iterator[ExpensiveResource]:
    """Set up ONE ExpensiveResource for the whole test session.

    Setup runs once before any test uses it.
    Teardown (close) runs once after the last test that used it finishes.
    """
    ExpensiveResource.reset_counter()
    resource = ExpensiveResource("session")
    yield resource          # ← setup / teardown boundary
    resource.close()        # guaranteed teardown


# ---------------------------------------------------------------------------
# Session-scope database (mirrors tasks_db_session from the book)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def db_session() -> Iterator[TaskStore]:
    """One TaskStore for the entire session — cheap per-test reset via db."""
    store = TaskStore()
    store.start()
    yield store
    store.stop()


# ---------------------------------------------------------------------------
# Function-scope: clean (empty) store for each test (mirrors tasks_db)
# ---------------------------------------------------------------------------

@pytest.fixture()
def db(db_session: TaskStore) -> Iterator[TaskStore]:
    """Empty store for each test — reuses the session connection."""
    db_session.delete_all()
    yield db_session
    # no extra teardown needed; next test will call delete_all() anyway


# ---------------------------------------------------------------------------
# Data fixtures — pure return values (session scope is fine; data is immutable)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def tasks_few() -> tuple:
    """Three tasks with unique summaries and owners."""
    return (
        Task("Write some code", "Brian", True),
        Task("Code review Brian's code", "Katie", False),
        Task("Fix what Brian did", "Michelle", False),
    )


@pytest.fixture(scope="session")
def tasks_multi_owner() -> tuple:
    """Nine tasks spread across three owners."""
    return (
        Task("Make a cookie", "Raphael"),
        Task("Use an emoji", "Raphael"),
        Task("Move to Berlin", "Raphael"),
        Task("Create", "Michelle"),
        Task("Inspire", "Michelle"),
        Task("Encourage", "Michelle"),
        Task("Do a handstand", "Daniel"),
        Task("Write some books", "Daniel"),
        Task("Eat ice cream", "Daniel"),
    )


# ---------------------------------------------------------------------------
# Composite fixtures — chains that depend on other fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def db_3_tasks(db: TaskStore, tasks_few: tuple) -> TaskStore:
    """Store pre-populated with exactly 3 unique tasks."""
    for t in tasks_few:
        db.add(t)
    return db


@pytest.fixture()
def db_multi_owner(db: TaskStore, tasks_multi_owner: tuple) -> TaskStore:
    """Store pre-populated with 9 tasks across 3 owners."""
    for t in tasks_multi_owner:
        db.add(t)
    return db


# ===========================================================================
# 1. Basic fixture tests — data return
# ===========================================================================

@pytest.fixture()
def sample_task() -> Task:
    """A simple data fixture — no setup/teardown needed."""
    return Task("write tests", "alice", False)


def test_fixture_returns_data(sample_task: Task):
    """Fixture should supply a valid Task to the test."""
    assert sample_task.summary == "write tests"
    assert sample_task.done is False


def test_two_tests_same_fixture(sample_task: Task):
    """A second test using the same fixture gets a fresh instance."""
    assert isinstance(sample_task, Task)


# ===========================================================================
# 2. Setup/teardown with yield — the core pattern
# ===========================================================================

def test_add_returns_valid_id(db: TaskStore):
    """GIVEN an empty store / WHEN a task is added / THEN id is int."""
    task_id = db.add(Task("do something"))
    assert isinstance(task_id, int)


def test_added_task_retrievable(db: TaskStore):
    """Task retrieved by id should be equivalent to the one added."""
    task = Task("sit in chair", "me", True)
    task_id = db.add(task)
    assert equivalent(db.get(task_id), task)


def test_add_increases_count(db_3_tasks: TaskStore):
    """GIVEN a db with 3 tasks / WHEN one more is added / THEN count == 4."""
    db_3_tasks.add(Task("throw a party"))
    assert db_3_tasks.count() == 4


# ===========================================================================
# 3. Fixture chaining — fixtures depending on other fixtures
# ===========================================================================

def test_multi_owner_count(db_multi_owner: TaskStore):
    """db_multi_owner depends on db which depends on db_session."""
    assert db_multi_owner.count() == 9


def test_find_by_owner_uses_fixture(db_multi_owner: TaskStore):
    """Each owner should have exactly 3 tasks."""
    for owner in ["Raphael", "Michelle", "Daniel"]:
        owned = find_by_owner(db_multi_owner.list_tasks(), owner)
        assert len(owned) == 3


# ===========================================================================
# 4. Fixture scope demonstration
# ===========================================================================

@pytest.fixture(scope="function")
def func_resource() -> Iterator[ExpensiveResource]:
    r = ExpensiveResource("function")
    yield r
    r.close()


@pytest.fixture(scope="module")
def mod_resource() -> Iterator[ExpensiveResource]:
    r = ExpensiveResource("module")
    yield r
    r.close()


def test_scope_function_a(func_resource: ExpensiveResource):
    """Function-scope: this test gets its OWN instance."""
    assert func_resource.use().startswith("Resource(function")


def test_scope_function_b(func_resource: ExpensiveResource):
    """Function-scope: different instance than test_scope_function_a."""
    assert func_resource.use().startswith("Resource(function")


def test_scope_module_a(mod_resource: ExpensiveResource):
    """Module-scope: SAME instance shared with test_scope_module_b."""
    label = mod_resource.use()
    assert "module" in label


def test_scope_module_b(mod_resource: ExpensiveResource):
    """Module-scope: same instance as test_scope_module_a."""
    label = mod_resource.use()
    assert "module" in label


def test_scope_session(session_resource: ExpensiveResource):
    """Session-scope: same instance used across ALL tests in this run."""
    assert "session" in session_resource.use()


# ===========================================================================
# 5. autouse — fixture runs without being named in the test parameter list
# ===========================================================================

_timing_log: list = []


@pytest.fixture(autouse=True)
def record_test_start():
    """autouse: runs before EVERY test in this module automatically."""
    start = time.monotonic()
    yield
    elapsed = time.monotonic() - start
    _timing_log.append(elapsed)


def test_autouse_proves_fixture_ran():
    """The autouse timing fixture should have logged at least one entry."""
    # At this point record_test_start has already run for previous tests
    assert isinstance(_timing_log, list)  # just checks the list exists


# ===========================================================================
# 6. usefixtures on a class
# ===========================================================================

@pytest.mark.usefixtures("db")
class TestTaskOperations:
    """All methods in this class use the db fixture via usefixtures."""

    def test_empty_store_count(self, db: TaskStore):
        """Fresh db should start at count=0."""
        assert db.count() == 0

    def test_update_task(self, db: TaskStore):
        """update() should change the stored task."""
        task_id = db.add(Task("original", "alice"))
        db.update(task_id, Task("updated", "alice", True))
        updated = db.get(task_id)
        assert updated.summary == "updated"
        assert updated.done is True

    def test_delete_task(self, db: TaskStore):
        """delete() should remove the task from the store."""
        task_id = db.add(Task("delete me"))
        db.delete(task_id)
        with pytest.raises(ValueError):
            db.get(task_id)


# ===========================================================================
# 7. Fixture renaming with name=
# ===========================================================================

@pytest.fixture(name="lue")
def ultimate_answer_to_life_the_universe_and_everything() -> int:
    """Renamed fixture: tests reference it as 'lue', not the full fn name."""
    return 42


def test_renamed_fixture(lue: int):
    """Accessing a renamed fixture by its short alias 'lue'."""
    assert lue == 42


# ===========================================================================
# 8. Parametrized fixtures — every test using the fixture runs N times
# ===========================================================================

tasks_to_try = (
    Task("sleep", done=True),
    Task("wake", "brian"),
    Task("breathe", "BRIAN", True),
    Task("exercise", "BrIaN", False),
)
task_ids = ["Task({},{},{})".format(t.summary, t.owner, t.done) for t in tasks_to_try]


# 8a. No explicit ids — pytest generates a_task0, a_task1, ...
@pytest.fixture(params=tasks_to_try)
def a_task(request):
    """Parametrized fixture without ids."""
    return request.param


def test_add_a_task(db: TaskStore, a_task: Task):
    """Each task variant should be stored and retrieved correctly."""
    task_id = db.add(a_task)
    assert equivalent(db.get(task_id), a_task)


# 8b. ids= as a list of strings — readable node labels
@pytest.fixture(params=tasks_to_try, ids=task_ids)
def b_task(request):
    """Parametrized fixture with explicit string ids."""
    return request.param


def test_add_b_task(db: TaskStore, b_task: Task):
    """Same behaviour, better-labelled node ids."""
    task_id = db.add(b_task)
    assert equivalent(db.get(task_id), b_task)


# 8c. ids= as a callable — generates id per parameter value
def task_id_func(fixture_value: Task) -> str:
    t = fixture_value
    return "Task({},{},{})".format(t.summary, t.owner, t.done)


@pytest.fixture(params=tasks_to_try, ids=task_id_func)
def c_task(request):
    """Parametrized fixture with an id-generating function."""
    return request.param


def test_add_c_task(db: TaskStore, c_task: Task):
    """Same behaviour; id function called per param."""
    task_id = db.add(c_task)
    assert equivalent(db.get(task_id), c_task)


# 8d. Parametrized fixture with multiple backend types
@pytest.fixture(params=["dict", "list"], ids=["DictBackend", "ListBackend"])
def backend(request):
    """Swap DictBackend ↔ ListBackend — same tests, two implementations."""
    cls = BACKENDS[request.param]
    b = cls()
    yield b
    b.clear()


def test_backend_add_and_count(backend):
    """Both backends should add tasks and count them correctly."""
    backend.add(Task("alpha"))
    backend.add(Task("beta"))
    assert backend.count() == 2


def test_backend_get(backend):
    """Both backends should return the correct task by id."""
    task_id = backend.add(Task("gamma", "grace", True))
    t = backend.get(task_id)
    assert t.summary == "gamma"
    assert t.done is True


# ===========================================================================
# 9. ERROR vs FAIL distinction
# ===========================================================================

@pytest.fixture()
def broken_fixture():
    """This fixture deliberately raises — the test shows ERROR not FAIL."""
    raise RuntimeError("fixture crashed during setup")
    yield  # noqa: unreachable — makes it a generator for clarity


# Uncomment to see ERROR (not FAIL) in the report:
# def test_error_from_fixture(broken_fixture):
#     """If the fixture raises, pytest reports ERROR, not FAIL.
#     That's the key distinction: ERROR = problem in fixture code,
#     FAIL = problem in the test assertion itself.
#     """
#     assert True  # never reached — error happens in setup


# ===========================================================================
# 10. Fixture that yields data (setup + data + teardown in one function)
# ===========================================================================

@pytest.fixture()
def store_with_alice(db: TaskStore) -> Iterator[TaskStore]:
    """Yield a store pre-loaded with Alice's tasks."""
    db.add(Task("write docs", "alice"))
    db.add(Task("write tests", "alice"))
    yield db
    # teardown: db fixture (called after us) will delete_all on next test


def test_alice_has_two_tasks(store_with_alice: TaskStore):
    """store_with_alice fixture should have exactly 2 tasks for alice."""
    alices = find_by_owner(store_with_alice.list_tasks(), "alice")
    assert len(alices) == 2


def test_tasks_summary_after_fixture(store_with_alice: TaskStore):
    """tasks_summary should reflect the data loaded in the fixture."""
    result = tasks_summary(store_with_alice.list_tasks())
    assert result["total"] == 2
    assert result["pending"] == 2


# ===========================================================================
# INTENTIONALLY FAILING TEST (commented out)
# Uncomment to see how a failing assert inside a test shows FAIL,
# while a failing assert inside a fixture shows ERROR.
# ===========================================================================

# def test_intentional_fail(db: TaskStore):
#     """
#     This test fails because the assertion is wrong.
#     pytest reports FAIL — the problem is here, in the test body.
#     Compare with test_error_from_fixture (above) which shows ERROR.
#     """
#     db.add(Task("one"))
#     assert db.count() == 99  # intentionally wrong
