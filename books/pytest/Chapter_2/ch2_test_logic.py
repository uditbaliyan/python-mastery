"""
test_logic.py — Chapter 2: Writing Test Functions
Pytest test suite demonstrating every Chapter 2 concept:

  • assert rewriting & rich diffs
  • pytest.raises (type check + message check)
  • Custom markers: @smoke, @get
  • Builtin markers: @skip, @skipif, @xfail
  • Test classes
  • Parametrize: single param, multiple params, ids, pytest.param
  • Subset selection with -k and -m

Run examples
------------
pytest test_logic.py -v
pytest test_logic.py -v -m smoke
pytest test_logic.py -v -m "smoke and not get"
pytest test_logic.py -v -k "raises"
pytest test_logic.py -v -k "raises and not delete"
pytest test_logic.py -v test_logic.py::TestUpdate
pytest test_logic.py -v test_logic.py::TestUpdate::test_bad_task
pytest test_logic.py -v --tb=short
pytest test_logic.py -rs          # show skip reasons
"""

import pytest

from ch2_logic import (
    Task,
    TaskStore,
    __version__,
    build_tasks,
    bulk_add,
    equivalent,
    is_valid_task,
    normalize_owner,
    tasks_summary,
)


# ===========================================================================
# Fixtures
# ===========================================================================

@pytest.fixture
def store() -> TaskStore:
    """Fresh, empty TaskStore for each test."""
    return TaskStore()


@pytest.fixture
def populated_store(store: TaskStore) -> TaskStore:
    """Store pre-loaded with three tasks spanning different states."""
    store.add(Task("write tests", "alice", False))
    store.add(Task("review PR", "bob", True))
    store.add(Task("deploy", "alice", False))
    return store


# ===========================================================================
# 1. Basic assert tests — validating normal behaviour
# ===========================================================================

def test_task_defaults():
    """A Task() with no args equals one with all explicit defaults."""
    assert Task() == Task(None, None, False, None)


def test_task_asdict():
    """_asdict() maps every field to its value."""
    t = Task("do something", "okken", True, 21)
    assert t._asdict() == {
        "summary": "do something",
        "owner": "okken",
        "done": True,
        "id": 21,
    }


def test_task_replace():
    """_replace() leaves un-mentioned fields intact."""
    before = Task("finish book", "brian", False)
    after = before._replace(id=10, done=True)
    assert after == Task("finish book", "brian", True, 10)


def test_equivalent_ignores_id():
    """equivalent() should return True even when ids differ."""
    t1 = Task("read", "alice", False, 1)
    t2 = Task("read", "alice", False, 99)
    assert equivalent(t1, t2)


def test_equivalent_detects_diff():
    """equivalent() should return False when summary or owner differs."""
    t1 = Task("sit there", "brian")
    t2 = Task("do something", "okken")
    assert not equivalent(t1, t2)


def test_add_returns_int_id(store: TaskStore):
    """add() should return an integer id."""
    task_id = store.add(Task("breathe"))
    assert isinstance(task_id, int)


def test_added_task_retrievable(store: TaskStore):
    """get() using the id from add() should return an equivalent task."""
    task = Task("sit in chair", "me", True)
    task_id = store.add(task)
    retrieved = store.get(task_id)
    assert equivalent(retrieved, task)


def test_count_after_adds(store: TaskStore):
    """count() should reflect the number of tasks added."""
    store.add(Task("one"))
    store.add(Task("two"))
    assert store.count() == 2


# ===========================================================================
# 2. Assert rewriting demo — rich diffs appear on failure
# ===========================================================================

def test_dict_equality_rich_diff():
    """Show how pytest diffs differing dicts.

    This test PASSES because the tasks are intentionally made equal.
    Swap 'okken' → 'okkem' in t2 to trigger the famous dict diff output.
    """
    t1_dict = Task("make sandwich", "okken")._asdict()
    t2_dict = Task("make sandwich", "okken")._asdict()  # identical → passes
    assert t1_dict == t2_dict


# ===========================================================================
# 3. Exception tests — pytest.raises
# ===========================================================================

def test_add_raises_on_non_task(store: TaskStore):
    """add() must raise TypeError when given something that isn't a Task."""
    with pytest.raises(TypeError):
        store.add("not a Task object")


def test_get_raises_on_non_int_id(store: TaskStore):
    """get() must raise TypeError when given a non-integer id."""
    with pytest.raises(TypeError):
        store.get("123")


def test_get_raises_on_missing_id(store: TaskStore):
    """get() must raise ValueError for an id that doesn't exist."""
    with pytest.raises(ValueError, match="No task with id=99"):
        store.get(99)


def test_delete_raises_on_non_int(store: TaskStore):
    """delete() must raise TypeError for a non-int id."""
    with pytest.raises(TypeError):
        store.delete({"dict instead": 1})


def test_list_raises_on_non_str_owner(store: TaskStore):
    """list_tasks() must raise TypeError when owner is not str or None."""
    with pytest.raises(TypeError):
        store.list_tasks(owner=123)


def test_bulk_add_raises_on_old_version(store: TaskStore):
    """bulk_add() must raise NotImplementedError on version < 0.2.0."""
    if __version__ >= "0.2.0":
        pytest.skip("version already supports bulk_add")
    with pytest.raises(NotImplementedError, match="requires version >= 0.2.0"):
        bulk_add(store, [Task("one"), Task("two")])


# ===========================================================================
# 4. Custom markers — run with: pytest -m smoke | pytest -m "smoke and get"
# ===========================================================================

@pytest.mark.smoke
def test_add_smoke(store: TaskStore):
    """Smoke: add + get round-trip — essential health check."""
    t = Task("smoke test task", "tester")
    tid = store.add(t)
    assert equivalent(store.get(tid), t)


@pytest.mark.smoke
@pytest.mark.get
def test_get_smoke(populated_store: TaskStore):
    """Smoke + get: get() returns the right task."""
    t = populated_store.get(1)
    assert t.summary == "write tests"


@pytest.mark.get
def test_get_by_id(populated_store: TaskStore):
    """get: retrieving each inserted task succeeds."""
    for task_id in [1, 2, 3]:
        assert populated_store.get(task_id).id == task_id


# ===========================================================================
# 5. Builtin markers: skip, skipif, xfail
# ===========================================================================

@pytest.mark.skip(reason="misunderstood the API — unique_id returns next available id")
def test_unique_id_always_different(store: TaskStore):
    """Calling unique_id() twice should return different numbers (WRONG assumption)."""
    id_1 = store.unique_id()
    id_2 = store.unique_id()
    assert id_1 != id_2


def test_unique_id_not_in_store(populated_store: TaskStore):
    """unique_id() should return an id not already used."""
    existing_ids = [t.id for t in populated_store.list_tasks()]
    uid = populated_store.unique_id()
    assert uid not in existing_ids


@pytest.mark.skipif(
    __version__ < "0.2.0",
    reason="bulk_add not supported until version 0.2.0",
)
def test_bulk_add(store: TaskStore):
    """bulk_add() should insert all tasks and return correct ids."""
    tasks = [Task("one"), Task("two"), Task("three")]
    ids = bulk_add(store, tasks)
    assert len(ids) == 3
    assert all(isinstance(i, int) for i in ids)


@pytest.mark.xfail(
    __version__ < "0.2.0",
    reason="bulk_add not supported until version 0.2.0",
)
def test_bulk_add_xfail(store: TaskStore):
    """Same test as above, but using xfail instead of skipif.

    With xfail the test RUNS and is expected to fail.
    If it passes, pytest reports XPASS.
    """
    ids = bulk_add(store, [Task("one"), Task("two")])
    assert len(ids) == 2


@pytest.mark.xfail()
def test_task_is_a_duck(store: TaskStore):
    """Demonstrates a definite xfail — a task is not a duck."""
    uid = store.unique_id()
    assert uid == "a duck"


@pytest.mark.xfail()
def test_task_is_not_a_duck(store: TaskStore):
    """Demonstrates XPASS — this xfail expectation will be wrong."""
    uid = store.unique_id()
    assert uid != "a duck"


# ===========================================================================
# 6. Test classes — grouping related tests
# ===========================================================================

class TestUpdate:
    """All tests for TaskStore.update() in one class."""

    def test_bad_id(self, store: TaskStore):
        """update() must raise TypeError for a non-int task_id."""
        with pytest.raises(TypeError):
            store.update(task_id={"dict instead": 1}, task=Task())

    def test_bad_task(self, store: TaskStore):
        """update() must raise TypeError when task is not a Task."""
        with pytest.raises(TypeError):
            store.update(task_id=1, task="not a task")

    def test_missing_id(self, store: TaskStore):
        """update() must raise ValueError when task_id doesn't exist."""
        with pytest.raises(ValueError):
            store.update(task_id=999, task=Task("update me"))

    def test_update_changes_field(self, populated_store: TaskStore):
        """update() should replace the stored task."""
        new_task = Task("updated summary", "alice", True)
        populated_store.update(1, new_task)
        retrieved = populated_store.get(1)
        assert retrieved.summary == "updated summary"
        assert retrieved.done is True


# ===========================================================================
# 7. Parametrized tests
# ===========================================================================

# 7a. Single parameter
@pytest.mark.parametrize("task", [
    Task("sleep", done=True),
    Task("wake", "brian"),
    Task("breathe", "BRIAN", True),
    Task("exercise", "BrIaN", False),
])
def test_add_single_param(task: Task, store: TaskStore):
    """Each task variant should be stored and retrieved equivalently."""
    task_id = store.add(task)
    retrieved = store.get(task_id)
    assert equivalent(retrieved, task)


# 7b. Multiple parameters (readable node ids in output)
@pytest.mark.parametrize("summary, owner, done", [
    ("sleep", None, False),
    ("wake", "brian", False),
    ("breathe", "BRIAN", True),
    ("eat eggs", "BrIaN", False),
])
def test_add_multi_param(summary: str, owner, done: bool, store: TaskStore):
    """Demonstrate multiple parametrize args → readable node ids like [sleep-None-False]."""
    task = Task(summary, owner, done)
    task_id = store.add(task)
    retrieved = store.get(task_id)
    assert equivalent(retrieved, task)


# 7c. pytest.param with explicit ids — clearest output
@pytest.mark.parametrize("task", [
    pytest.param(Task("create"), id="just summary"),
    pytest.param(Task("inspire", "Michelle"), id="summary/owner"),
    pytest.param(Task("encourage", "Michelle", True), id="summary/owner/done"),
])
def test_add_with_ids(task: Task, store: TaskStore):
    """pytest.param ids produce human-readable node identifiers."""
    task_id = store.add(task)
    retrieved = store.get(task_id)
    assert equivalent(retrieved, task)


# 7d. Parametrize on a class — same data runs through every method
tasks_to_try = (
    Task("sleep", done=True),
    Task("wake", "brian"),
    Task("breathe", "BRIAN", True),
    Task("exercise", "BrIaN", False),
)
task_ids = [
    "Task({},{},{})".format(t.summary, t.owner, t.done) for t in tasks_to_try
]


@pytest.mark.parametrize("task", tasks_to_try, ids=task_ids)
class TestAdd:
    """Parametrized class — both methods receive each task variant."""

    def test_equivalent(self, task: Task, store: TaskStore):
        """Stored task is equivalent (ignoring id) to the original."""
        task_id = store.add(task)
        assert equivalent(store.get(task_id), task)

    def test_valid_id(self, task: Task, store: TaskStore):
        """id returned by add() matches the id on the stored task."""
        task_id = store.add(task)
        assert store.get(task_id).id == task_id


# 7e. Parametrize validation helpers
@pytest.mark.parametrize("task, expected", [
    (Task("valid", "alice", False), True),
    (Task("also valid", done=True), True),
    (Task("", "alice", False), False),       # empty summary → invalid
    (Task("   ", "alice", False), False),    # whitespace-only summary → invalid
])
def test_is_valid_task(task: Task, expected: bool):
    """is_valid_task() must correctly classify valid and invalid tasks."""
    assert is_valid_task(task) == expected


@pytest.mark.parametrize("owner, expected", [
    ("Alice", "alice"),
    ("  BOB  ", "bob"),
    (None, None),
    ("   ", None),
])
def test_normalize_owner(owner, expected):
    """normalize_owner() should lowercase and strip whitespace."""
    assert normalize_owner(owner) == expected


# ===========================================================================
# 8. Summary helper
# ===========================================================================

def test_tasks_summary_correct(populated_store: TaskStore):
    """tasks_summary() should count total/done/pending accurately."""
    all_tasks = populated_store.list_tasks()
    result = tasks_summary(all_tasks)
    assert result["total"] == 3
    assert result["done"] == 1
    assert result["pending"] == 2


def test_tasks_summary_empty():
    """tasks_summary([]) should return all zeros."""
    assert tasks_summary([]) == {"total": 0, "done": 0, "pending": 0}


# ===========================================================================
# INTENTIONALLY FAILING TEST (commented out)
# Uncomment to see assertion rewriting + rich diff output in action.
# Run with: pytest test_logic.py::test_intentional_task_diff -v
# Then try: --tb=short  --tb=line  --tb=long
# ===========================================================================

# def test_intentional_task_diff():
#     """
#     Triggers a namedtuple diff — pytest shows EXACTLY which fields differ.
#
#     Expected output:
#         E  At index 0 diff: 'sit there' != 'do something'
#         E  Full diff:
#         E  - Task(summary='sit there', owner='brian', ...)
#         E  ?                ^^^ ^^^  ^^^^
#         E  + Task(summary='do something', owner='okken', ...)
#     """
#     t1 = Task("sit there", "brian")
#     t2 = Task("do something", "okken")
#     assert t1 == t2
