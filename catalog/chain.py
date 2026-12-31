"""Prerequisite chain traversal functions."""

from __future__ import annotations

from catalog.catalog import Catalog
from catalog.codes import normalize_code


def all_prerequisites(catalog: Catalog, code: str) -> list[str]:
    """Return all prerequisites for a course, in topological order.

    Args:
        catalog: The course catalog.
        code: The course code to find prerequisites for.

    Returns:
        A list of prerequisite course codes in topological order (each course
        appears after its own prerequisites), with alphabetical tie-breaking.
        The course itself is not included.

    Raises:
        KeyError: If the course code is not in the catalog.
        ValueError: If a prerequisite cycle is detected.
    """
    # Normalize the input code
    normalized_code = normalize_code(code)

    # Check that the course exists in catalog
    if normalized_code not in catalog:
        raise KeyError(f"Course not found: {code}")

    # Three-color marking for cycle detection
    # 0 = unvisited, 1 = visiting (in current path), 2 = visited
    state: dict[str, int] = {}
    result: set[str] = set()

    def dfs(course_code: str, path: list[str]) -> None:
        """Depth-first search with cycle detection."""
        # Check if already processed
        if course_code in state:
            if state[course_code] == 1:
                # Found a cycle - construct cycle message
                # Find where this course appears in path
                cycle_start = path.index(course_code)
                cycle = path[cycle_start:] + [course_code]
                raise ValueError(f"Prerequisite cycle detected: {' -> '.join(cycle)}")
            return

        # Mark as visiting
        state[course_code] = 1
        path.append(course_code)

        # Get the course (may be None if prerequisite not in catalog)
        course = catalog.get(course_code)

        if course is not None:
            # Process prerequisites first (normalize each one)
            for prereq in course.prerequisites:
                normalized_prereq = normalize_code(prereq)
                dfs(normalized_prereq, path)

        # Mark as visited
        state[course_code] = 2
        path.pop()

    # Start DFS from the target course to detect cycles and find all transitive prerequisites
    dfs(normalized_code, [])

    # Now collect prerequisites (not including the target course itself)
    target_course = catalog.get(normalized_code)
    if target_course is not None:
        for prereq in target_course.prerequisites:
            normalized_prereq = normalize_code(prereq)
            _collect_prereqs(catalog, normalized_prereq, normalized_code, result)

    # Convert to list and topologically sort
    # We need to sort such that each course comes after its prerequisites
    return _topological_sort(catalog, result)


def _collect_prereqs(catalog: Catalog, code: str, target: str, result: set[str]) -> None:
    """Recursively collect all prerequisites, excluding the target course."""
    if code == target:
        return  # Don't add target course
    if code in result:
        return  # Already collected

    result.add(code)
    course = catalog.get(code)
    if course is not None:
        for prereq in course.prerequisites:
            normalized_prereq = normalize_code(prereq)
            _collect_prereqs(catalog, normalized_prereq, target, result)


def _topological_sort(catalog: Catalog, courses: set[str]) -> list[str]:
    """Sort courses topologically with alphabetical tie-breaking.

    Each course appears after all its prerequisites that are in the set.
    Alphabetical order is used as tie-breaker for courses at the same level.
    """
    if not courses:
        return []

    # Build dependency graph within the set
    # For each course, find its prerequisites that are also in the set
    in_degree: dict[str, int] = {c: 0 for c in courses}
    dependents: dict[str, list[str]] = {c: [] for c in courses}

    for course_code in courses:
        course = catalog.get(course_code)
        if course is not None:
            for prereq in course.prerequisites:
                normalized_prereq = normalize_code(prereq)
                if normalized_prereq in courses:
                    in_degree[course_code] += 1
                    dependents[normalized_prereq].append(course_code)

    # Kahn's algorithm with alphabetical ordering
    # Start with courses that have no prerequisites in the set
    ready = sorted([c for c in courses if in_degree[c] == 0])
    result: list[str] = []

    while ready:
        # Take the first alphabetically
        course = ready.pop(0)
        result.append(course)

        # Update dependents
        for dependent in dependents[course]:
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                # Insert in alphabetical position
                ready.append(dependent)
                ready.sort()

    return result


def units_before(catalog: Catalog, code: str) -> int:
    """Return the total competency units required before starting a course.

    This is the sum of competency units for all prerequisites of the course.

    Args:
        catalog: The course catalog.
        code: The course code.

    Returns:
        Total competency units for all prerequisites. Missing prerequisites
        contribute 0 units.
    """
    prereqs = all_prerequisites(catalog, code)
    return catalog.total_units(prereqs)
