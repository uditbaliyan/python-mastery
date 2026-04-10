"""
test_logic.py — Chapter 1: Getting Started with pytest
Pytest test suite that validates logic.py while demonstrating
the key Chapter 1 concepts: test discovery, assertions, markers,
fixtures, parametrization, and outcome categories.

Run with:
    pytest test_logic.py -v
    pytest test_logic.py -v -k "defaults"
    pytest test_logic.py -v -m smoke
    pytest test_logic.py --collect-only
    pytest test_logic.py -x
    pytest test_logic.py --tb=short
    pytest test_logic.py --durations=5
"""

import pytest

from logic import (
    Task,
    TaskRegistry,
    assign_task,
    complete_task,
    find_by_owner,
    summarise_tasks,
    task_from_dict,
    task_to_dict,
)


# ===========================================================================
# Fixtures — reusable setup; scope="function" by default (each test is fresh)
# ===========================================================================

@pytest.fixture
def empty_registry() -> TaskRegistry:
    """A fresh, empty TaskRegistry for each test."""
    return TaskRegistry()


@pytest.fixture
def populated_registry(empty_registry: TaskRegistry) -> TaskRegistry:
    """Registry pre-loaded with three tasks."""
    empty_registry.add("Write tests", owner="alice")
    empty_registry.add("Review PR", owner="bob")
    empty_registry.add("Deploy to staging", owner="alice")
    return empty_registry


@pytest.fixture
def sample_tasks() -> list:
    """A plain list of Task objects for functional helpers."""
    return [
        Task("Buy milk", "brian", False, 1),
        Task("Finish book", "alice", True, 2),
        Task("Write report", "brian", False, 3),
    ]


# ===========================================================================
# 1. Basic Tests — prove normal (happy-path) behaviour
# ===========================================================================

def test_task_defaults():
    """A Task created with no args should use declared defaults."""
    t = Task()
    assert t == Task(None, None, False, None)


def test_task_member_access():
    """Named fields should be accessible by attribute name."""
    t = Task("buy milk", "brian")
    assert t.summary == "buy milk"
    assert t.owner == "brian"
    assert t.done is False
    assert t.id is None


def test_task_to_dict():
    """task_to_dict() should return a dict with all four fields."""
    t = Task("do something", "okken", True, 21)
    result = task_to_dict(t)
    assert result == {"summary": "do something", "owner": "okken", "done": True, "id": 21}


def test_task_replace():
    """complete_task() should return a new Task with done=True."""
    t = Task("finish book", "brian", False)
    completed = complete_task(t)
    assert completed.done is True
    assert completed.summary == t.summary  # other fields unchanged


def test_assign_task():
    """assign_task() should return a new Task with the updated owner."""
    t = Task("write docs")
    updated = assign_task(t, "carol")
    assert updated.owner == "carol"
    assert updated.summary == "write docs"  # unchanged


# ===========================================================================
# 2. Edge-Case Tests — boundary conditions and unusual but valid inputs
# ===========================================================================

def test_task_from_dict_partial():
    """task_from_dict() should accept partial field dictionaries."""
    t = task_from_dict({"summary": "partial"})
    assert t.summary == "partial"
    assert t.done is False
    assert t.id is None


def test_task_from_dict_all_fields():
    """task_from_dict() should correctly map every field."""
    data = {"summary": "full", "owner": "dave", "done": True, "id": 99}
    t = task_from_dict(data)
    assert t == Task("full", "dave", True, 99)


def test_assign_task_strips_whitespace():
    """assign_task() must strip leading/trailing whitespace from owner."""
    t = Task("clean up")
    result = assign_task(t, "  eve  ")
    assert result.owner == "eve"


def test_registry_ids_are_sequential(empty_registry: TaskRegistry):
    """Each added task should receive an auto-incremented integer id."""
    t1 = empty_registry.add("First")
    t2 = empty_registry.add("Second")
    assert t2.id == t1.id + 1


def test_registry_count(populated_registry: TaskRegistry):
    """count() should reflect the number of tasks added."""
    assert populated_registry.count() == 3


def test_registry_list_pending(populated_registry: TaskRegistry):
    """list_pending() should only return tasks where done=False."""
    populated_registry.complete(1)
    pending = populated_registry.list_pending()
    assert all(not t.done for t in pending)
    assert len(pending) == 2


# ===========================================================================
# 3. Parametrized Tests — same assertion logic across many inputs
# ===========================================================================

@pytest.mark.parametrize("summary,owner,done,task_id", [
    ("Task A", "alice", False, 1),
    ("Task B", "bob", True, 2),
    ("Task C", None, False, None),
])
def test_task_fields_roundtrip(summary, owner, done, task_id):
    """Creating a Task and reading its fields should always round-trip."""
    t = Task(summary, owner, done, task_id)
    assert t.summary == summary
    assert t.owner == owner
    assert t.done == done
    assert t.id == task_id


@pytest.mark.parametrize("data,expected_summary", [
    ({"summary": "alpha"}, "alpha"),
    ({"summary": "beta", "owner": "frank"}, "beta"),
    ({"summary": "gamma", "done": True, "id": 7}, "gamma"),
])
def test_task_from_dict_summary(data, expected_summary):
    """task_from_dict() should always capture the summary correctly."""
    assert task_from_dict(data).summary == expected_summary


@pytest.mark.parametrize("tasks,owner,expected_count", [
    ([Task("a", "alice"), Task("b", "bob"), Task("c", "alice")], "alice", 2),
    ([Task("a", "alice"), Task("b", "bob")], "carol", 0),
    ([], "alice", 0),
])
def test_find_by_owner(tasks, owner, expected_count):
    """find_by_owner() should return only tasks matching the exact owner."""
    result = find_by_owner(tasks, owner)
    assert len(result) == expected_count
    assert all(t.owner == owner for t in result)


# ===========================================================================
# 4. Marker-based Tests — run subset with: pytest -m smoke
# ===========================================================================

@pytest.mark.smoke
def test_task_creation_smoke():
    """Smoke: basic Task instantiation works at all."""
    t = Task("quick smoke test")
    assert t.summary == "quick smoke test"


@pytest.mark.smoke
def test_registry_add_smoke(empty_registry: TaskRegistry):
    """Smoke: adding one task returns a Task with an id."""
    t = empty_registry.add("smoke task")
    assert t.id is not None


# ===========================================================================
# 5. Exception / Failure Tests — validate that errors are raised correctly
# ===========================================================================

def test_task_from_dict_raises_on_unknown_field():
    """task_from_dict() should raise KeyError for unrecognised fields."""
    with pytest.raises(KeyError, match="Unknown Task fields"):
        task_from_dict({"summary": "ok", "colour": "red"})


def test_assign_task_raises_on_empty_owner():
    """assign_task() should reject an empty string owner."""
    t = Task("a task")
    with pytest.raises(ValueError, match="non-empty"):
        assign_task(t, "")


def test_assign_task_raises_on_whitespace_only_owner():
    """assign_task() should reject whitespace-only owner strings."""
    t = Task("a task")
    with pytest.raises(ValueError):
        assign_task(t, "   ")


def test_registry_get_raises_on_missing_id(empty_registry: TaskRegistry):
    """registry.get() should raise KeyError when the id doesn't exist."""
    with pytest.raises(KeyError, match="No task with id=99"):
        empty_registry.get(99)


def test_registry_add_raises_on_empty_summary(empty_registry: TaskRegistry):
    """registry.add() must reject an empty summary."""
    with pytest.raises(ValueError, match="non-empty"):
        empty_registry.add("")


# ===========================================================================
# 6. Summarise helper tests
# ===========================================================================

def test_summarise_tasks(sample_tasks: list):
    """summarise_tasks() should correctly count total/done/pending."""
    result = summarise_tasks(sample_tasks)
    assert result["total"] == 3
    assert result["done"] == 1
    assert result["pending"] == 2


def test_summarise_empty_list():
    """summarise_tasks() on an empty list should return all zeros."""
    result = summarise_tasks([])
    assert result == {"total": 0, "done": 0, "pending": 0}


# ===========================================================================
# INTENTIONALLY FAILING TEST (commented out)
# Uncomment to see how pytest reports a failure — great for learning -v, --tb
# ===========================================================================

# def test_intentional_failure():
#     """
#     This test is designed to fail.
#     It demonstrates pytest's diff output and traceback styles.
#
#     Run with:
#         pytest test_logic.py::test_intentional_failure -v
#         pytest test_logic.py::test_intentional_failure --tb=short
#         pytest test_logic.py::test_intentional_failure --tb=line
#     """
#     result = summarise_tasks([Task("x", done=False), Task("y", done=True)])
#     # Intentional wrong expectation to trigger diff output:
#     assert result == {"total": 2, "done": 2, "pending": 0}
