"""Tests for catalog.search.courses_by_units()."""

import unittest

from catalog.search import courses_by_units
from tests.fixtures import sample_catalog


class CoursesByUnitsTests(unittest.TestCase):
    # ------------------------------------------------------------------ #
    # Basic filtering                                                      #
    # ------------------------------------------------------------------ #

    def test_courses_in_range(self) -> None:
        """AC-1: courses_by_units returns codes matching the unit range."""
        catalog = sample_catalog()
        # C949=4, C950=4, D335=3, D197=1, D333=3, D287=3
        # Range [3, 4] should return C949, C950, D287, D335, D333
        result = courses_by_units(catalog, 3, 4)
        self.assertIn("C949", result)
        self.assertIn("C950", result)
        self.assertIn("D287", result)
        self.assertIn("D335", result)
        self.assertIn("D333", result)
        self.assertNotIn("D197", result)  # 1 CU

    # ------------------------------------------------------------------ #
    # Boundary conditions (AC-2)                                          #
    # ------------------------------------------------------------------ #

    def test_includes_min_boundary(self) -> None:
        """AC-2: min_units=4 includes courses with exactly 4 CU."""
        catalog = sample_catalog()
        result = courses_by_units(catalog, 4, 4)
        self.assertIn("C949", result)  # 4 CU
        self.assertIn("C950", result)  # 4 CU
        # Should NOT include 3 CU courses
        self.assertNotIn("D335", result)
        self.assertNotIn("D333", result)
        self.assertNotIn("D287", result)

    def test_includes_max_boundary(self) -> None:
        """AC-2: max_units=4 includes courses with exactly 4 CU."""
        catalog = sample_catalog()
        result = courses_by_units(catalog, 3, 4)
        # Both 3 CU and 4 CU courses should be included
        self.assertIn("C949", result)  # 4 CU
        self.assertIn("C950", result)  # 4 CU
        self.assertIn("D335", result)  # 3 CU

    # ------------------------------------------------------------------ #
    # Output format (AC-3)                                                 #
    # ------------------------------------------------------------------ #

    def test_codes_uppercase(self) -> None:
        """AC-3: All returned codes are uppercase."""
        catalog = sample_catalog()
        result = courses_by_units(catalog, 1, 10)
        for code in result:
            self.assertEqual(code, code.upper())

    def test_codes_sorted_alphabetically(self) -> None:
        """AC-3: Returned list is sorted alphabetically."""
        catalog = sample_catalog()
        result = courses_by_units(catalog, 1, 10)
        self.assertEqual(result, sorted(result))

    # ------------------------------------------------------------------ #
    # Empty results (AC-4)                                                 #
    # ------------------------------------------------------------------ #

    def test_empty_result(self) -> None:
        """AC-4: Impossible range returns empty list."""
        catalog = sample_catalog()
        # No courses have 100+ CU
        result = courses_by_units(catalog, 100, 200)
        self.assertEqual(result, [])

    # ------------------------------------------------------------------ #
    # Input validation (AC-5)                                              #
    # ------------------------------------------------------------------ #

    def test_negative_min_raises(self) -> None:
        """AC-5: min_units < 0 raises ValueError."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as ctx:
            courses_by_units(catalog, -1, 5)
        self.assertEqual(str(ctx.exception), "min_units cannot be negative")

    def test_min_greater_than_max_raises(self) -> None:
        """AC-5: min_units > max_units raises ValueError."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as ctx:
            courses_by_units(catalog, 5, 3)
        self.assertEqual(str(ctx.exception), "min_units cannot exceed max_units")


if __name__ == "__main__":
    unittest.main()
