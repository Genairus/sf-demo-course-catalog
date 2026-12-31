"""Unlock relationships: which courses become available after completing a course."""

from __future__ import annotations

from catalog.catalog import Catalog
from catalog.codes import InvalidCourseCode, normalize_code


def unlocked_by(code: str, catalog: Catalog) -> list[str]:
    """Return a sorted list of course codes that have `code` as a prerequisite.

    Args:
        code: The course code to find unlocked courses for.
        catalog: The catalog to search.

    Returns:
        A sorted list of course codes that have `code` as a prerequisite.

    Raises:
        InvalidCourseCode: If `code` is malformed.
        ValueError: If `code` is not found in the catalog.
    """
    # Step 1: Normalize the input code (letting InvalidCourseCode propagate)
    normalized_code = normalize_code(code)

    # Step 2: Verify the code exists in the catalog
    if catalog.get(normalized_code) is None:
        raise ValueError(f"unknown course code: {code!r}")

    # Step 3: Iterate through all courses and find those that have this code as a prerequisite
    result: list[str] = []
    for course_code, course in catalog._courses.items():
        if normalized_code in course.prerequisites:
            result.append(course_code)

    # Step 4: Return sorted list
    return sorted(result)
