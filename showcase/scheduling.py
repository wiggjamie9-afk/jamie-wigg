"""Recalculate the AI9 simulation decision and experiment with work allocation."""
from math import isfinite
from heapq import heappush, heappop


def gain(before: float, after: float) -> float:
    """Percentage decrease in simulated completion time, without rounding."""
    if not all(isfinite(n) and n > 0 for n in (before, after)):
        raise ValueError("Expected finite positive completion times")
    return 100 * (before - after) / before


def schedule(tasks, workers, longest_first=False):
    """List scheduling for independent jobs on equal-speed workers.

    This small teaching example returns the original index, worker, start
    and completion time for each job. All jobs are available at time zero.
    """
    if type(workers) is not int or workers < 1:
        raise ValueError("Worker count must be a positive integer")
    jobs = list(enumerate(tasks))
    if any(not isfinite(t) or t <= 0 for _, t in jobs):
        raise ValueError("Invalid job length")
    if longest_first:
        jobs.sort(key=lambda job: -job[1])
    available = [(0, i) for i in range(workers)]
    allocations = []
    for i, duration in jobs:
        start, worker = heappop(available)
        allocations.append((i, worker, start, start + duration))
        heappush(available, (start + duration, worker))
    return allocations
