"""Tests for catalog.summary.term_units()."""

import unittest

from catalog import Catalog
from catalog.summary import term_units
from tests.fixtures import sample_catalog


class TermUnitsTests(unittest.TestCase):
    # ------------------------------------------------------------------ #
    # Basic behavior (AC-1, AC-3)
    # ------------------------------------------------------------------ #

    def test_empty_plan_returns_empty_list(self) -> None:
        """AC-1: No terms → empty list."""
        catalog = sample_catalog()
        result = term_units([], catalog)
        self.assertEqual(result, [])

    def test_empty_term_returns_zero(self) -> None:
        """AC-1: An empty term has zero CUs."""
        catalog = sample_catalog()
        result = term_units([[]], catalog)
        self.assertEqual(result, [0])

    def test_single_term_single_course(self) -> None:
        """AC-1: Single term with one course returns correct CU count."""
        catalog = sample_catalog()
        # C949 = 4 CU
        result = term_units([["C949"]], catalog)
        self.assertEqual(result, [4])

    def test_single_term_multiple_courses(self) -> None:
        """AC-1: Single term with multiple courses sums CUs correctly."""
        catalog = sample_catalog()
        # C949=4 + D197=1 = 5 CU
        result = term_units([["C949", "D197"]], catalog)
        self.assertEqual(result, [5])

    def test_multiple_terms(self) -> None:
        """AC-1: Multiple terms each get their own CU total."""
        catalog = sample_catalog()
        # Term 1: C949=4 CU
        # Term 2: D335=3 + D197=1 = 4 CU
        # Term 3: C950=4 + D333=3 = 7 CU
        result = term_units([["C949"], ["D335", "D197"], ["C950", "D333"]], catalog)
        self.assertEqual(result, [4, 4, 7])

    # ------------------------------------------------------------------ #
    # Normalization (AC-2)
    # ------------------------------------------------------------------ #

    def test_lowercase_code_same_as_uppercase(self) -> None:
        """AC-2: Lowercase codes are normalized and look up the same course."""
        catalog = sample_catalog()
        # c949 and C949 should both return 4 CU
        result = term_units([["c949"]], catalog)
        self.assertEqual(result, [4])

    def test_mixed_case_normalized(self) -> None:
        """AC-2: Mixed case codes are normalized correctly."""
        catalog = sample_catalog()
        # c949 and C949 are the same course
        result = term_units([["C949"], ["c949"]], catalog)
        self.assertEqual(result, [4, 4])

    # ------------------------------------------------------------------ #
    # Deduplication (AC-4)
    # ------------------------------------------------------------------ #

    def test_duplicate_same_case_counts_once(self) -> None:
        """AC-4: Duplicate course codes in same term are deduplicated."""
        catalog = sample_catalog()
        # C949 appears twice but should only count once (4 CU)
        result = term_units([["C949", "C949"]], catalog)
        self.assertEqual(result, [4])

    def test_duplicate_different_case_counts_once(self) -> None:
        """AC-4: Duplicate codes with different case are deduplicated."""
        catalog = sample_catalog()
        # C949 and c949 are the same course, should count once (4 CU)
        result = term_units([["C949", "c949"]], catalog)
        self.assertEqual(result, [4])

    def test_same_course_different_terms_counts_each(self) -> None:
        """AC-4: Same course in different terms counts in each term."""
        catalog = sample_catalog()
        # C949 in both terms: each term gets 4 CU
        result = term_units([["C949"], ["C949"]], catalog)
        self.assertEqual(result, [4, 4])

    # ------------------------------------------------------------------ #
    # Error handling (AC-5)
    # ------------------------------------------------------------------ #

    def test_unknown_code_raises_valueerror(self) -> None:
        """AC-5: Unknown course code raises ValueError."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as ctx:
            term_units([["Z999"]], catalog)
        self.assertIn("Z999", str(ctx.exception))
        self.assertIn("term 1", str(ctx.exception))

    def test_malformed_code_raises_valueerror(self) -> None:
        """AC-5: Malformed course code raises ValueError."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as ctx:
            term_units([["not-a-code"]], catalog)
        self.assertIn("not-a-code", str(ctx.exception))
        self.assertIn("term 1", str(ctx.exception))

    def test_error_message_includes_code_and_term(self) -> None:
        """AC-5: Error message format includes the code and term number."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as ctx:
            term_units([["Z999"]], catalog)
        self.assertEqual(str(ctx.exception), "unknown course code 'Z999' in term 1")

    def test_error_in_second_term(self) -> None:
        """AC-5: Error in a later term reports correct term number."""
        catalog = sample_catalog()
        # First term is valid, second term has unknown code
        with self.assertRaises(ValueError) as ctx:
            term_units([["C949"], ["Z999"]], catalog)
        self.assertIn("Z999", str(ctx.exception))
        self.assertIn("term 2", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
