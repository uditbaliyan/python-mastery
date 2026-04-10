"""
logic.py — Chapter 2: Writing Test Functions
Core implementations that serve as the system under test.

Demonstrates: assertion-worthy logic, exception contracts,
version-gated behaviour, and parametrization-friendly APIs.
"""

from __future__ import annotations

from collections import namedtuple
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Versioning (used to demonstrate skip / skipif / xfail)
# ---------------------------------------------------------------------------

__version__ = "0.1.0"

# ---------------------------------------------------------------------------
# 1. Task data structure (baseline, mirrors the book's Tasks project)
# ---------------------------------------------------------------------------

Task = namedtuple("Task", ["summary", "owner", "done", "id"])
Task.__new__.__defaults__ = (None, None, False, None)


def equivalent(t1: Task, t2: Task) -> bool:
    """Return True if two Tasks are equal on every field except id.

    Useful when comparing a freshly-created task (id=None) with one
    retrieved from a store that has an auto-assigned id.
    """
    return t1.summary == t2.summary and t1.owner == t2.owner and t1.done == t2.done


# ---------------------------------------------------------------------------
# 2. TaskStore — minimal in-memory store with typed exceptions
# ---------------------------------------------------------------------------

class TaskStore:
    """Simple in-memory task store.  Raises typed exceptions for bad input.

    Exception contract (important for test_logic.py):
        - add(task)        raises TypeError  if task is not a Task
        - get(task_id)     raises TypeError  if task_id is not an int
                           raises ValueError if task_id not in store
        - update(task_id, task)
                           raises TypeError  if either arg is wrong type
                           raises ValueError if task_id not in store
        - delete(task_id)  raises TypeError  if task_id is not an int
                           raises ValueError if task_id not in store
        - list_tasks(owner)raises TypeError  if owner is not str | None
    """

    def __init__(self) -> None:
        self._store: Dict[int, Task] = {}
        self._next_id: int = 1

    # ---- public API --------------------------------------------------------

    def add(self, task: Task) -> int:
        """Store a task; return its new integer id."""
        if not isinstance(task, Task):
            raise TypeError(f"task must be a Task, got {type(task).__name__}")
        stored = task._replace(id=self._next_id)
        self._store[self._next_id] = stored
        self._next_id += 1
        return stored.id

    def get(self, task_id: int) -> Task:
        """Retrieve a task by id."""
        if not isinstance(task_id, int):
            raise TypeError(f"task_id must be int, got {type(task_id).__name__}")
        if task_id not in self._store:
            raise ValueError(f"No task with id={task_id}")
        return self._store[task_id]

    def update(self, task_id: int, task: Task) -> None:
        """Replace the stored task at task_id with the given task."""
        if not isinstance(task_id, int):
            raise TypeError(f"task_id must be int, got {type(task_id).__name__}")
        if not isinstance(task, Task):
            raise TypeError(f"task must be a Task, got {type(task).__name__}")
        if task_id not in self._store:
            raise ValueError(f"No task with id={task_id}")
        self._store[task_id] = task._replace(id=task_id)

    def delete(self, task_id: int) -> None:
        """Remove a task by id."""
        if not isinstance(task_id, int):
            raise TypeError(f"task_id must be int, got {type(task_id).__name__}")
        if task_id not in self._store:
            raise ValueError(f"No task with id={task_id}")
        del self._store[task_id]

    def list_tasks(self, owner: Optional[str] = None) -> List[Task]:
        """Return all tasks, optionally filtered by owner."""
        if owner is not None and not isinstance(owner, str):
            raise TypeError(f"owner must be str or None, got {type(owner).__name__}")
        tasks = list(self._store.values())
        if owner is not None:
            tasks = [t for t in tasks if t.owner == owner]
        return tasks

    def count(self) -> int:
        """Return total number of tasks in the store."""
        return len(self._store)

    def unique_id(self) -> int:
        """Return an integer not currently used as a task id."""
        return self._next_id  # always one ahead of the last inserted id

    def clear(self) -> None:
        """Remove all tasks (test teardown helper)."""
        self._store.clear()
        self._next_id = 1


# ---------------------------------------------------------------------------
# 3. Validation helpers — demonstrate assert-worthy pure functions
# ---------------------------------------------------------------------------

def is_valid_task(task: Task) -> bool:
    """Return True only if task has a non-empty summary and valid done flag."""
    return bool(task.summary and task.summary.strip()) and isinstance(task.done, bool)


def normalize_owner(owner: Optional[str]) -> Optional[str]:
    """Strip whitespace and lower-case the owner name; return None if blank."""
    if owner is None:
        return None
    cleaned = owner.strip().lower()
    return cleaned if cleaned else None


def tasks_summary(tasks: List[Task]) -> Dict[str, int]:
    """Return {'total': N, 'done': N, 'pending': N} for a list of tasks."""
    total = len(tasks)
    done = sum(1 for t in tasks if t.done)
    return {"total": total, "done": done, "pending": total - done}


# ---------------------------------------------------------------------------
# 4. Version-gated feature — demonstrates skip / skipif / xfail patterns
# ---------------------------------------------------------------------------

def bulk_add(store: TaskStore, tasks: List[Task]) -> List[int]:
    """Add multiple tasks atomically; return list of new ids.

    .. versionadded:: 0.2.0
        Raises NotImplementedError on versions prior to 0.2.0.
    """
    if __version__ < "0.2.0":
        raise NotImplementedError(
            f"bulk_add requires version >= 0.2.0 (current: {__version__})"
        )
    return [store.add(t) for t in tasks]


# ---------------------------------------------------------------------------
# 5. Parametrization-friendly helpers
# ---------------------------------------------------------------------------

def build_tasks(specs: List[Tuple]) -> List[Task]:
    """Convert a list of (summary, owner, done) tuples into Task objects."""
    return [Task(summary, owner, done) for summary, owner, done in specs]
