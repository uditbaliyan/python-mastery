"""
ch3_logic.py — Chapter 3: pytest Fixtures
Core implementations that serve as the system under test.

Designed to be maximally fixture-friendly:
  - Stateful classes that need setup/teardown
  - Data structures that benefit from shared session state
  - Version-aware behaviour for scope demonstration
  - Multiple backend variants for parametrized-fixture demo
"""

from __future__ import annotations

from collections import namedtuple
from typing import Dict, Iterator, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Task data structure
# ---------------------------------------------------------------------------

Task = namedtuple("Task", ["summary", "owner", "done", "id"])
Task.__new__.__defaults__ = (None, None, False, None)


def equivalent(t1: Task, t2: Task) -> bool:
    """True if two Tasks match on every field except id."""
    return t1.summary == t2.summary and t1.owner == t2.owner and t1.done == t2.done


# ---------------------------------------------------------------------------
# 1. Baseline: TaskStore — in-memory store (needs init before use)
# ---------------------------------------------------------------------------

class NotInitialisedError(RuntimeError):
    """Raised when the store is used before start() is called."""


class TaskStore:
    """Minimal in-memory task store.

    Lifecycle
    ---------
    store = TaskStore()
    store.start()          # setup  (like tasks.start_tasks_db())
    ...use store...
    store.stop()           # teardown (like tasks.stop_tasks_db())

    This mirrors the Tasks project's start/stop pattern and makes the class
    ideal for demonstrating fixture setup/teardown with yield.
    """

    def __init__(self) -> None:
        self._data: Dict[int, Task] = {}
        self._next_id: int = 1
        self._running: bool = False

    # ---- lifecycle ---------------------------------------------------------

    def start(self) -> None:
        """Initialise the store (must be called before any data operations)."""
        self._data.clear()
        self._next_id = 1
        self._running = True

    def stop(self) -> None:
        """Shut down the store."""
        self._running = False

    def _check(self) -> None:
        if not self._running:
            raise NotInitialisedError("Call start() before using TaskStore")

    def delete_all(self) -> None:
        """Clear all tasks but keep the store running (used between tests)."""
        self._check()
        self._data.clear()
        self._next_id = 1

    # ---- CRUD --------------------------------------------------------------

    def add(self, task: Task) -> int:
        self._check()
        if not isinstance(task, Task):
            raise TypeError(f"Expected Task, got {type(task).__name__}")
        stored = task._replace(id=self._next_id)
        self._data[self._next_id] = stored
        self._next_id += 1
        return stored.id

    def get(self, task_id: int) -> Task:
        self._check()
        if not isinstance(task_id, int):
            raise TypeError(f"task_id must be int, got {type(task_id).__name__}")
        if task_id not in self._data:
            raise ValueError(f"No task with id={task_id}")
        return self._data[task_id]

    def update(self, task_id: int, task: Task) -> None:
        self._check()
        if not isinstance(task_id, int):
            raise TypeError(f"task_id must be int")
        if not isinstance(task, Task):
            raise TypeError(f"Expected Task, got {type(task).__name__}")
        if task_id not in self._data:
            raise ValueError(f"No task with id={task_id}")
        self._data[task_id] = task._replace(id=task_id)

    def delete(self, task_id: int) -> None:
        self._check()
        if task_id not in self._data:
            raise ValueError(f"No task with id={task_id}")
        del self._data[task_id]

    def list_tasks(self, owner: Optional[str] = None) -> List[Task]:
        self._check()
        tasks = list(self._data.values())
        return [t for t in tasks if t.owner == owner] if owner is not None else tasks

    def count(self) -> int:
        self._check()
        return len(self._data)

    def unique_id(self) -> int:
        """Return an integer not currently used as a task id."""
        self._check()
        return self._next_id


# ---------------------------------------------------------------------------
# 2. Improved: dual-backend store — parametrized fixture target
#    Both backends expose the same interface; tests are backend-agnostic.
# ---------------------------------------------------------------------------

class DictBackend:
    """Default in-memory backend (always available)."""

    def __init__(self) -> None:
        self._store: Dict[int, Task] = {}
        self._seq: int = 1

    def add(self, task: Task) -> int:
        stored = task._replace(id=self._seq)
        self._store[self._seq] = stored
        self._seq += 1
        return stored.id

    def get(self, task_id: int) -> Task:
        if task_id not in self._store:
            raise ValueError(f"No task with id={task_id}")
        return self._store[task_id]

    def list_all(self) -> List[Task]:
        return list(self._store.values())

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()
        self._seq = 1


class ListBackend:
    """Alternative backend backed by a list (demonstrates backend swap)."""

    def __init__(self) -> None:
        self._store: List[Task] = []

    def add(self, task: Task) -> int:
        task_id = len(self._store) + 1
        stored = task._replace(id=task_id)
        self._store.append(stored)
        return stored.id

    def get(self, task_id: int) -> Task:
        for t in self._store:
            if t.id == task_id:
                return t
        raise ValueError(f"No task with id={task_id}")

    def list_all(self) -> List[Task]:
        return list(self._store)

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()


# Registry so tests can request backends by name
BACKENDS = {
    "dict": DictBackend,
    "list": ListBackend,
}


# ---------------------------------------------------------------------------
# 3. Pure helper functions — no state, always fixture-compatible
# ---------------------------------------------------------------------------

def tasks_summary(tasks: List[Task]) -> Dict[str, int]:
    """{'total': N, 'done': N, 'pending': N}."""
    total = len(tasks)
    done = sum(1 for t in tasks if t.done)
    return {"total": total, "done": done, "pending": total - done}


def find_by_owner(tasks: List[Task], owner: str) -> List[Task]:
    """All tasks matching the exact owner name."""
    return [t for t in tasks if t.owner == owner]


def bulk_add(store: TaskStore, tasks: List[Task]) -> List[int]:
    """Add multiple tasks and return their ids."""
    return [store.add(t) for t in tasks]


# ---------------------------------------------------------------------------
# 4. Scoped-resource simulation — used to illustrate fixture scope costs
# ---------------------------------------------------------------------------

class ExpensiveResource:
    """Simulates a resource that is costly to create (e.g. a DB connection).

    Tracks how many times it has been instantiated — useful for showing
    the difference between function-scope (many inits) and session-scope
    (one init) fixtures.
    """

    _instance_count: int = 0

    def __init__(self, label: str = "default") -> None:
        ExpensiveResource._instance_count += 1
        self.label = label
        self.instance_number = ExpensiveResource._instance_count
        self._active = True

    def use(self) -> str:
        if not self._active:
            raise RuntimeError("Resource has been closed")
        return f"Resource({self.label}, instance #{self.instance_number})"

    def close(self) -> None:
        self._active = False

    @classmethod
    def reset_counter(cls) -> None:
        cls._instance_count = 0
