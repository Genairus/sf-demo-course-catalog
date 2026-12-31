"""Tests for unlock relationships: which courses become available after completing a course."""

import unittest

from catalog import unlocked_by
from catalog.codes import InvalidCourseCode
from tests.fixtures import sample_catalog


class UnlockedByTests(unittest.TestCase):
    """Test cases for the unlocked_by function.

    Coverage per plan:
    - AC-1: Finding courses that require a given course (C949 unlocks C950)
    - AC-2: Multiple courses requiring one (D335 and D197 both unlock D287)
    - AC-3: Case-insensitive code handling ('c949' works like 'C949')
    - AC-4: ValueError for malformed codes
    - AC-5: ValueError for unknown-but-valid-format codes
    """

    def test_c949_unlocks_c950(self) -> None:
        """C949 is a prerequisite for C950."""
        catalog = sample_catalog()
        result = unlocked_by("C949", catalog)
        self.assertEqual(result, ["C950"])

    def test_d335_unlocks_d287(self) -> None:
        """D335 is one of the prerequisites for D287."""
        catalog = sample_catalog()
        result = unlocked_by("D335", catalog)
        self.assertEqual(result, ["D287"])

    def test_d197_unlocks_d287(self) -> None:
        """D197 is one of the prerequisites for D287."""
        catalog = sample_catalog()
        result = unlocked_by("D197", catalog)
        self.assertEqual(result, ["D287"])

    def test_course_unlocked_by_multiple_prereqs(self) -> None:
        """D287 is unlocked by both D335 and D197 (multiple courses require same prereq)."""
        catalog = sample_catalog()
        # Both D335 and D197 are prerequisites for D287
        d335_unlocks = unlocked_by("D335", catalog)
        d197_unlocks = unlocked_by("D197", catalog)
        self.assertEqual(d335_unlocks, ["D287"])
        self.assertEqual(d197_unlocks, ["D287"])

    def test_case_insensitive_lowercase(self) -> None:
        """Lowercase course code works correctly."""
        catalog = sample_catalog()
        result = unlocked_by("c949", catalog)
        self.assertEqual(result, ["C950"])

    def test_case_insensitive_uppercase(self) -> None:
        """Uppercase course code works correctly."""
        catalog = sample_catalog()
        result = unlocked_by("C949", catalog)
        self.assertEqual(result, ["C950"])

    def test_case_insensitive_mixed_case(self) -> None:
        """Mixed case course code works correctly."""
        catalog = sample_catalog()
        result = unlocked_by("c949", catalog)
        self.assertEqual(result, ["C950"])

    def test_course_with_whitespace(self) -> None:
        """Course code with surrounding whitespace works correctly."""
        catalog = sample_catalog()
        result = unlocked_by(" C949 ", catalog)
        self.assertEqual(result, ["C950"])

    def test_malformed_code_raises_invalidcoursecCode(self) -> None:
        """Malformed code raises InvalidCourseCode."""
        catalog = sample_catalog()
        with self.assertRaises(InvalidCourseCode):
            unlocked_by("not-a-code", catalog)

    def test_malformed_code_too_short_raises(self) -> None:
        """Code with too few digits raises InvalidCourseCode."""
        catalog = sample_catalog()
        with self.assertRaises(InvalidCourseCode):
            unlocked_by("C99", catalog)

    def test_malformed_code_no_letter_raises(self) -> None:
        """Code without letter prefix raises InvalidCourseCode."""
        catalog = sample_catalog()
        with self.assertRaises(InvalidCourseCode):
            unlocked_by("1234", catalog)

    def test_malformed_code_only_letters_raises(self) -> None:
        """Code with only letters raises InvalidCourseCode."""
        catalog = sample_catalog()
        with self.assertRaises(InvalidCourseCode):
            unlocked_by("ABCD", catalog)

    def test_unknown_valid_format_code_raises_valueerror(self) -> None:
        """Unknown course code with valid format raises ValueError."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as context:
            unlocked_by("Z999", catalog)
        self.assertIn("Z999", str(context.exception))
        self.assertIn("unknown", str(context.exception).lower())

    def test_unknown_valid_format_code_message_contains_code(self) -> None:
        """ValueError message contains the unknown code."""
        catalog = sample_catalog()
        with self.assertRaises(ValueError) as context:
            unlocked_by("X123", catalog)
        self.assertIn("X123", str(context.exception))

    def test_no_courses_unlocked_returns_empty_list(self) -> None:
        """Course that nothing requires returns empty list (C950)."""
        catalog = sample_catalog()
        # C950 has prerequisites but nothing requires it
        result = unlocked_by("C950", catalog)
        self.assertEqual(result, [])

    def test_d287_no_courses_unlocked(self) -> None:
        """D287 has prerequisites but nothing requires it."""
        catalog = sample_catalog()
        result = unlocked_by("D287", catalog)
        self.assertEqual(result, [])

    def test_d333_no_courses_unlocked(self) -> None:
        """D333 has no prerequisites and nothing requires it."""
        catalog = sample_catalog()
        result = unlocked_by("D333", catalog)
        self.assertEqual(result, [])

    def test_result_is_sorted(self) -> None:
        """Result list is sorted alphabetically."""
        catalog = sample_catalog()
        result = unlocked_by("D335", catalog)
        self.assertEqual(result, sorted(result))

    def test_single_prereq_unlock(self) -> None:
        """Single prerequisite course relationship."""
        catalog = sample_catalog()
        # C949 only unlocks C950
        result = unlocked_by("C949", catalog)
        self.assertEqual(len(result), 1)
        self.assertEqual(result, ["C950"])


if __name__ == "__main__":
    unittest.main()
