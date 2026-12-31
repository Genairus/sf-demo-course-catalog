from __future__ import annotations

from catalog.catalog import Catalog


def courses_by_units(catalog: Catalog, min_units: int, max_units: int) -> list[str]:
    """Return course codes whose competency units fall within [min_units, max_units].

    Args:
        catalog: The catalog to search.
        min_units: Minimum competency units (inclusive).
        max_units: Maximum competency units (inclusive).

    Returns:
        A sorted list of uppercase course codes matching the unit range.

    Raises:
        ValueError: If min_units is negative or if min_units > max_units.
    """
    if min_units < 0:
        raise ValueError("min_units cannot be negative")
    if min_units > max_units:
        raise ValueError("min_units cannot exceed max_units")

    matching_codes = (
        code
        for code, course in catalog._courses.items()
        if min_units <= course.competency_units <= max_units
    )
    return sorted(matching_codes)
