"""Tests for catalog/chain.py prerequisite traversal functions."""

import unittest

from catalog import Catalog, Course
from catalog.chain import all_prerequisites, units_before


class AllPrerequisitesTests(unittest.TestCase):
    """Tests for all_prerequisites function."""

    def test_direct_prerequisites(self) -> None:
        """Course with direct prerequisites returns them."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Advanced", 3, prerequisites=("C100",)),
        ])
        result = all_prerequisites(catalog, "C200")
        self.assertEqual(result, ["C100"])

    def test_transitive_prerequisites(self) -> None:
        """Prerequisites chain is fully traversed."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Intermediate", 3, prerequisites=("C100",)),
            Course("C300", "Advanced", 3, prerequisites=("C200",)),
        ])
        result = all_prerequisites(catalog, "C300")
        self.assertEqual(result, ["C100", "C200"])

    def test_course_not_in_result(self) -> None:
        """The target course itself is not included in the result."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Advanced", 3, prerequisites=("C100",)),
        ])
        result = all_prerequisites(catalog, "C200")
        self.assertNotIn("C200", result)

    def test_no_duplicates(self) -> None:
        """Each prerequisite appears only once, even with shared prerequisites."""
        catalog = Catalog([
            Course("C100", "Base", 3),
            Course("C200", "Left", 3, prerequisites=("C100",)),
            Course("C300", "Right", 3, prerequisites=("C100",)),
            Course("C400", "Top", 3, prerequisites=("C200", "C300")),
        ])
        result = all_prerequisites(catalog, "C400")
        # C100 should appear only once
        self.assertEqual(result.count("C100"), 1)

    def test_topological_order(self) -> None:
        """Each course appears after its prerequisites."""
        catalog = Catalog([
            Course("C100", "Base", 3),
            Course("C200", "Level 2", 3, prerequisites=("C100",)),
            Course("C300", "Level 3", 3, prerequisites=("C200",)),
        ])
        result = all_prerequisites(catalog, "C300")
        # C100 must come before C200
        self.assertLess(result.index("C100"), result.index("C200"))

    def test_alphabetical_tie_breaking(self) -> None:
        """Courses at same level are sorted alphabetically."""
        catalog = Catalog([
            Course("B100", "B course", 3),
            Course("A100", "A course", 3),
            Course("C100", "C course", 3),
            Course("C200", "Top", 3, prerequisites=("A100", "B100", "C100")),
        ])
        result = all_prerequisites(catalog, "C200")
        # All three are direct prerequisites with no dependencies on each other
        # They should be sorted alphabetically
        self.assertEqual(result, ["A100", "B100", "C100"])

    def test_code_normalization_input(self) -> None:
        """Input code is normalized (case-insensitive)."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Advanced", 3, prerequisites=("C100",)),
        ])
        result = all_prerequisites(catalog, "c200")
        self.assertEqual(result, ["C100"])

    def test_code_normalization_stored_prerequisites(self) -> None:
        """Prerequisites from catalog are normalized."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Advanced", 3, prerequisites=("c100",)),  # lowercase stored
        ])
        result = all_prerequisites(catalog, "C200")
        # Result should have normalized (uppercase) code
        self.assertEqual(result, ["C100"])

    def test_empty_for_no_prerequisites(self) -> None:
        """Course without prerequisites returns empty list."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
        ])
        result = all_prerequisites(catalog, "C100")
        self.assertEqual(result, [])

    def test_keyerror_for_unknown_course(self) -> None:
        """Unknown course raises KeyError."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
        ])
        with self.assertRaises(KeyError):
            all_prerequisites(catalog, "Z999")

    def test_missing_prerequisites_included(self) -> None:
        """Prerequisites not in catalog are included but treated as leaf nodes."""
        catalog = Catalog([
            Course("C200", "Advanced", 3, prerequisites=("C100",)),  # C100 not in catalog
        ])
        result = all_prerequisites(catalog, "C200")
        self.assertEqual(result, ["C100"])

    def test_missing_prerequisites_no_further_traversal(self) -> None:
        """Missing prerequisites are treated as having no prerequisites of their own."""
        # If C100 is missing and has prereq C050, we don't traverse to C050
        # because C100 isn't in the catalog
        catalog = Catalog([
            Course("C200", "Advanced", 3, prerequisites=("C100",)),
        ])
        result = all_prerequisites(catalog, "C200")
        # C100 is included, but nothing beyond it (even if it were somehow prereq'd)
        self.assertEqual(result, ["C100"])

    def test_cycle_detection(self) -> None:
        """Prerequisite cycle raises ValueError."""
        # We need to create a cycle manually since Course is immutable
        # A -> B -> A
        catalog = Catalog([
            Course("A100", "Course A", 3, prerequisites=("B100",)),
            Course("B100", "Course B", 3, prerequisites=("A100",)),
        ])
        with self.assertRaises(ValueError) as context:
            all_prerequisites(catalog, "A100")
        self.assertIn("cycle", str(context.exception).lower())

    def test_self_referential_cycle(self) -> None:
        """Course that is its own prerequisite raises ValueError."""
        catalog = Catalog([
            Course("C100", "Self-ref", 3, prerequisites=("C100",)),
        ])
        with self.assertRaises(ValueError) as context:
            all_prerequisites(catalog, "C100")
        self.assertIn("cycle", str(context.exception).lower())

    def test_complex_dag(self) -> None:
        """Complex DAG with multiple paths is handled correctly."""
        #       D100
        #      /    \
        #    D200   D300
        #      \    /
        #       D400
        catalog = Catalog([
            Course("D100", "Base", 3),
            Course("D200", "Left", 3, prerequisites=("D100",)),
            Course("D300", "Right", 3, prerequisites=("D100",)),
            Course("D400", "Top", 3, prerequisites=("D200", "D300")),
        ])
        result = all_prerequisites(catalog, "D400")
        # D100 must come before D200 and D300
        self.assertLess(result.index("D100"), result.index("D200"))
        self.assertLess(result.index("D100"), result.index("D300"))
        # D200 and D300 must both be in the result before D400 would be
        # Check all are present
        self.assertEqual(set(result), {"D100", "D200", "D300"})

    def test_deep_chain(self) -> None:
        """Deep prerequisite chains are handled correctly."""
        # C100 <- C200 <- C300 <- C400 <- C500
        courses = [
            Course("C100", "Level 1", 3),
            Course("C200", "Level 2", 3, prerequisites=("C100",)),
            Course("C300", "Level 3", 3, prerequisites=("C200",)),
            Course("C400", "Level 4", 3, prerequisites=("C300",)),
            Course("C500", "Level 5", 3, prerequisites=("C400",)),
        ]
        catalog = Catalog(courses)
        result = all_prerequisites(catalog, "C500")
        self.assertEqual(result, ["C100", "C200", "C300", "C400"])


class UnitsBeforeTests(unittest.TestCase):
    """Tests for units_before function."""

    def test_units_simple(self) -> None:
        """Units are summed for simple prerequisites."""
        catalog = Catalog([
            Course("C100", "Intro", 4),
            Course("C200", "Advanced", 3, prerequisites=("C100",)),
        ])
        self.assertEqual(units_before(catalog, "C200"), 4)

    def test_units_chain(self) -> None:
        """Units are summed for transitive prerequisites."""
        catalog = Catalog([
            Course("C100", "Level 1", 2),
            Course("C200", "Level 2", 3, prerequisites=("C100",)),
            Course("C300", "Level 3", 4, prerequisites=("C200",)),
        ])
        self.assertEqual(units_before(catalog, "C300"), 5)  # 2 + 3

    def test_units_multiple_prerequisites(self) -> None:
        """Units are summed for multiple prerequisites at same level."""
        catalog = Catalog([
            Course("A100", "Course A", 2),
            Course("B100", "Course B", 3),
            Course("C200", "Combined", 4, prerequisites=("A100", "B100")),
        ])
        self.assertEqual(units_before(catalog, "C200"), 5)  # 2 + 3

    def test_units_with_missing_prerequisite(self) -> None:
        """Missing prerequisites contribute 0 units."""
        catalog = Catalog([
            Course("C200", "Advanced", 3, prerequisites=("C100",)),  # C100 missing
            Course("C300", "Top", 4, prerequisites=("C200",)),
        ])
        # C100 is missing (0 units), C200 has 3 units
        self.assertEqual(units_before(catalog, "C300"), 3)

    def test_units_no_prerequisites(self) -> None:
        """Course with no prerequisites has 0 units before."""
        catalog = Catalog([
            Course("C100", "Intro", 4),
        ])
        self.assertEqual(units_before(catalog, "C100"), 0)

    def test_units_uses_total_units(self) -> None:
        """Uses catalog.total_units which handles missing courses as zero."""
        catalog = Catalog([
            Course("D197", "Version Control", 1),
            Course("D335", "Python", 3, prerequisites=("D197",)),
            Course("D999", "Missing Prereq Course", 3, prerequisites=("Z888",)),
        ])
        # D197 exists (1 unit), plus missing prereq Z888 (0 units)
        # But calling for D999 which has Z888 as prereq
        self.assertEqual(units_before(catalog, "D999"), 0)  # Z888 is missing


if __name__ == "__main__":
    unittest.main()
