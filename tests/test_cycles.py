import unittest

from catalog import Catalog, Course
from catalog.cycles import find_prerequisite_cycles


class FindPrerequisiteCyclesTests(unittest.TestCase):
    def test_no_cycles_returns_empty_list(self) -> None:
        """A catalog with no prerequisites has no cycles."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Intermediate", 3),
            Course("C300", "Advanced", 3),
        ])
        self.assertEqual(find_prerequisite_cycles(catalog), [])

    def test_linear_chain_no_cycle(self) -> None:
        """A linear prerequisite chain is not a cycle."""
        catalog = Catalog([
            Course("C100", "Intro", 3),
            Course("C200", "Intermediate", 3, prerequisites=("C100",)),
            Course("C300", "Advanced", 3, prerequisites=("C200",)),
        ])
        self.assertEqual(find_prerequisite_cycles(catalog), [])

    def test_two_course_cycle(self) -> None:
        """Detect a simple two-course cycle: A requires B, B requires A."""
        catalog = Catalog([
            Course("C100", "Course A", 3, prerequisites=("C200",)),
            Course("C200", "Course B", 3, prerequisites=("C100",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C200", "C100"])

    def test_three_course_cycle(self) -> None:
        """Detect a three-course cycle: A -> B -> C -> A."""
        catalog = Catalog([
            Course("C100", "Course A", 3, prerequisites=("C300",)),
            Course("C200", "Course B", 3, prerequisites=("C100",)),
            Course("C300", "Course C", 3, prerequisites=("C200",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C200", "C300", "C100"])

    def test_self_prerequisite(self) -> None:
        """A course that requires itself is a cycle of one."""
        catalog = Catalog([
            Course("C100", "Self-referential", 3, prerequisites=("C100",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C100"])

    def test_unknown_prerequisite_ignored(self) -> None:
        """Unknown prerequisite codes are ignored and don't cause cycles."""
        catalog = Catalog([
            Course("C100", "Course", 3, prerequisites=("Z999",)),
        ])
        self.assertEqual(find_prerequisite_cycles(catalog), [])

    def test_diamond_no_cycle(self) -> None:
        """Diamond dependency pattern: two courses share one prereq, one course requires both."""
        catalog = Catalog([
            Course("C100", "Base", 3),
            Course("C200", "Left", 3, prerequisites=("C100",)),
            Course("C300", "Right", 3, prerequisites=("C100",)),
            Course("C400", "Top", 3, prerequisites=("C200", "C300")),
        ])
        self.assertEqual(find_prerequisite_cycles(catalog), [])

    def test_cycle_deduplication(self) -> None:
        """Same cycle found from multiple starting points is reported once."""
        catalog = Catalog([
            Course("C100", "A", 3, prerequisites=("C300",)),
            Course("C200", "B", 3, prerequisites=("C100",)),
            Course("C300", "C", 3, prerequisites=("C200",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        # Should find the same cycle exactly once regardless of starting point
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C200", "C300", "C100"])

    def test_multiple_cycles_deduplicated(self) -> None:
        """Same cycle found via different paths is reported once."""
        # A -> B -> A (cycle 1), starting from either A or B
        catalog = Catalog([
            Course("C100", "A", 3, prerequisites=("C200",)),
            Course("C200", "B", 3, prerequisites=("C100",)),
            Course("C300", "C", 3, prerequisites=("C100",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C200", "C100"])

    def test_two_separate_cycles(self) -> None:
        """Two independent cycles are both found."""
        catalog = Catalog([
            # First cycle: C100 <-> C200
            Course("C100", "A", 3, prerequisites=("C200",)),
            Course("C200", "B", 3, prerequisites=("C100",)),
            # Second cycle: C300 -> C400 -> C300
            Course("C300", "C", 3, prerequisites=("C400",)),
            Course("C400", "D", 3, prerequisites=("C300",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 2)
        # Cycles are sorted lexicographically
        self.assertEqual(cycles[0], ["C100", "C200", "C100"])
        self.assertEqual(cycles[1], ["C300", "C400", "C300"])

    def test_cycle_canonical_ordering(self) -> None:
        """Cycles start with the minimum code in canonical form."""
        # Create cycle: C300 -> C100 -> C200 -> C300
        # Minimum code is C100, so cycle should start there
        catalog = Catalog([
            Course("C100", "A", 3, prerequisites=("C200",)),
            Course("C200", "B", 3, prerequisites=("C300",)),
            Course("C300", "C", 3, prerequisites=("C100",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        # Should normalize to start with C100 (minimum)
        self.assertEqual(cycles[0][0], "C100")

    def test_empty_catalog(self) -> None:
        """Empty catalog has no cycles."""
        catalog = Catalog([])
        self.assertEqual(find_prerequisite_cycles(catalog), [])

    def test_case_insensitive_prerequisites(self) -> None:
        """Prerequisites are normalized, so different cases don't break cycle detection."""
        catalog = Catalog([
            Course("C100", "A", 3, prerequisites=("c200",)),  # lowercase
            Course("C200", "B", 3, prerequisites=("C100",)),
        ])
        cycles = find_prerequisite_cycles(catalog)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["C100", "C200", "C100"])


if __name__ == "__main__":
    unittest.main()
