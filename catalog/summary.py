"""CU (competency-unit) summary for multi-term course plans."""

from __future__ import annotations

from catalog.catalog import Catalog


def term_units(terms: list[list[str]], catalog: Catalog) -> list[int]:
    """Return a list of total CUs for each term.

    Args:
        terms: A list of terms, where each term is a list of course codes.
        catalog: The course catalog used to look up competency units.

    Returns:
        A list of integers where each element is the total competency units
        for the corresponding term.

    Raises:
        ValueError: If any course code is unknown or malformed. The error
            message includes the code and the 1-based term number.
    """
    result: list[int] = []

    for term_num, term in enumerate(terms, start=1):
        # Normalize and deduplicate codes within each term
        normalized_codes = set()
        total = 0

        for code in term:
            normalized = _normalize_and_validate(code, term_num)
            if normalized not in normalized_codes:
                normalized_codes.add(normalized)
                course = catalog.get(normalized)
                if course is None:
                    raise ValueError(
                        f"unknown course code '{code}' in term {term_num}"
                    )
                total += course.competency_units

        result.append(total)

    return result


def _normalize_and_validate(code: str, term_num: int) -> str:
    """Normalize a code and validate it's well-formed.

    Args:
        code: The course code to normalize.
        term_num: The 1-based term number (for error messages).

    Returns:
        The normalized course code.

    Raises:
        ValueError: If the code is malformed.
    """
    # Import here to avoid circular dependency and match catalog/load.py style
    from catalog.codes import normalize_code

    try:
        return normalize_code(code)
    except Exception:
        raise ValueError(f"unknown course code '{code}' in term {term_num}")
