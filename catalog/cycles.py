"""Prerequisite cycle detection using DFS with a recursion stack."""

from __future__ import annotations

from catalog.catalog import Catalog
from catalog.codes import InvalidCourseCode, normalize_code


def find_prerequisite_cycles(catalog: Catalog) -> list[list[str]]:
    """Find all prerequisite cycles in the catalog.

    Uses DFS with a recursion stack to detect back edges. Each cycle is
    reported exactly once using canonical ordering (minimum code first).

    Args:
        catalog: The course catalog to analyze.

    Returns:
        A list of cycles, where each cycle is a list of course codes
        starting with the minimum code in the cycle. Cycles are sorted
        lexicographically.
    """
    cycles_found: set[tuple[str, ...]] = set()
    visited: set[str] = set()

    def extract_cycle(path: list[str], target: str) -> list[str]:
        """Extract the cycle from the path, starting at target."""
        start_idx = path.index(target)
        return path[start_idx:]

    def canonicalize_cycle(cycle: list[str]) -> list[str]:
        """Rotate cycle to start with minimum code.

        Also considers the reversed sequence to ensure canonical form
        regardless of traversal direction.
        """
        min_val = min(cycle)
        min_idx = cycle.index(min_val)
        rotated = cycle[min_idx:] + cycle[:min_idx]

        # Also check the reversed cycle
        reversed_cycle = list(reversed(cycle))
        min_idx_rev = reversed_cycle.index(min_val)
        rotated_rev = reversed_cycle[min_idx_rev:] + reversed_cycle[:min_idx_rev]

        # Return the lexicographically smaller of the two rotations
        if rotated_rev < rotated:
            return rotated_rev
        return rotated

    def dfs(code: str, path: list[str], in_stack: set[str]) -> None:
        """Depth-first search with cycle detection."""
        if code in visited:
            return

        if code in in_stack:
            # Back edge detected - extract cycle
            cycle = extract_cycle(path, code)
            canonical = canonicalize_cycle(cycle)
            cycles_found.add(tuple(canonical))
            return

        in_stack.add(code)
        path.append(code)

        course = catalog.get(code)
        if course is not None:
            for prereq in course.prerequisites:
                try:
                    normalized_prereq = normalize_code(prereq)
                    dfs(normalized_prereq, path, in_stack)
                except InvalidCourseCode:
                    # Skip invalid prerequisite codes
                    pass

        path.pop()
        in_stack.remove(code)
        visited.add(code)

    # Iterate through all courses in the catalog in sorted order for determinism
    for code in sorted(catalog._courses.keys()):
        dfs(code, [], set())

    # Convert to list of lists, appending the starting code at the end to close the cycle,
    # and sort for deterministic output
    result = [list(cycle) + [cycle[0]] for cycle in cycles_found]
    result.sort(key=lambda c: tuple(c))
    return result
