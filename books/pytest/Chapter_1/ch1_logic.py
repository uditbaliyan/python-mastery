"""
logic.py — Chapter 1: Getting Started with pytest
Core implementations that serve as the system under test.

Demonstrates: namedtuple-based data structures, default values,
dict conversion, field replacement, and validation utilities.
"""

from collections import namedtuple
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# 1. Baseline: Task namedtuple (mirrors the book's Tasks project)
# ---------------------------------------------------------------------------

Task = namedtuple("Task", ["summary", "owner", "done", "id"])
Task.__new__.__defaults__ = (None, None, False, None)


def task_from_dict(data: Dict[str, Any]) -> Task:
    """Create a Task from a plain dictionary.

    Args:
        data: dict with any subset of Task fields.

    Returns:
        A Task namedtuple populated from the dict.

    Raises:
        KeyError: if an unrecognised field name is provided.
    """
    allowed = set(Task._fields)
    unknown = set(data) - allowed
    if unknown:
        raise KeyError(f"Unknown Task fields: {unknown}")
    return Task(
        summary=data.get("summary"),
        owner=data.get("owner"),
        done=data.get("done", False),
        id=data.get("id"),
    )


def task_to_dict(task: Task) -> Dict[str, Any]:
    """Return a plain dict representation of a Task (wraps _asdict)."""
    return task._asdict()


def complete_task(task: Task) -> Task:
    """Return a new Task with done=True, leaving other fields unchanged."""
    return task._replace(done=True)


def assign_task(task: Task, owner: str) -> Task:
    """Return a new Task with the given owner."""
    if not owner or not owner.strip():
        raise ValueError("Owner must be a non-empty string.")
    return task._replace(owner=owner.strip())


# ---------------------------------------------------------------------------
# 2. Improved: TaskRegistry — manages a small in-memory collection
# ---------------------------------------------------------------------------

class TaskRegistry:
    """Minimal in-memory registry for Task objects.

    Demonstrates stateful logic that is easy to test with fixtures.
    """

    def __init__(self) -> None:
        self._store: Dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, summary: str, owner: Optional[str] = None) -> Task:
        """Create and store a new Task; returns the stored Task with an id."""
        if not summary or not summary.strip():
            raise ValueError("Summary must be a non-empty string.")
        task = Task(summary=summary.strip(), owner=owner, done=False, id=self._next_id)
        self._store[self._next_id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task:
        """Retrieve a Task by id.

        Raises:
            KeyError: if the id does not exist.
        """
        if task_id not in self._store:
            raise KeyError(f"No task with id={task_id}")
        return self._store[task_id]

    def complete(self, task_id: int) -> Task:
        """Mark a task as done; returns the updated Task."""
        task = self.get(task_id)
        updated = task._replace(done=True)
        self._store[task_id] = updated
        return updated

    def list_pending(self) -> List[Task]:
        """Return all tasks that are not yet done, sorted by id."""
        return sorted(
            (t for t in self._store.values() if not t.done),
            key=lambda t: t.id,
        )

    def count(self) -> int:
        """Total number of tasks in the registry."""
        return len(self._store)

    def clear(self) -> None:
        """Remove all tasks (useful for test teardown)."""
        self._store.clear()
        self._next_id = 1


# ---------------------------------------------------------------------------
# 3. Advanced: assertion-friendly helpers (used to study pytest output)
# ---------------------------------------------------------------------------

def summarise_tasks(tasks: List[Task]) -> Dict[str, int]:
    """Return a breakdown dict: {'total': N, 'done': N, 'pending': N}."""
    total = len(tasks)
    done = sum(1 for t in tasks if t.done)
    return {"total": total, "done": done, "pending": total - done}


def find_by_owner(tasks: List[Task], owner: str) -> List[Task]:
    """Filter tasks by exact owner name (case-sensitive)."""
    return [t for t in tasks if t.owner == owner]
