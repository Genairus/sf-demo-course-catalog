import unittest
from datetime import datetime, timezone, tzinfo

from catalog.auth import Session, can_edit_catalog


class NoOffset(tzinfo):
    """A tzinfo that gives no UTC offset, so Python treats its datetimes as naive."""

    def utcoffset(self, dt: datetime | None) -> None:
        return None

    def dst(self, dt: datetime | None) -> None:
        return None

    def tzname(self, dt: datetime | None) -> None:
        return None


class SessionTests(unittest.TestCase):
    """Tests for Session dataclass (AC-1)."""

    def test_session_is_frozen(self) -> None:
        """Session should be immutable (frozen dataclass)."""
        session = Session(role="editor", expires_at=datetime(2025, 1, 1, tzinfo=timezone.utc))
        with self.assertRaises(AttributeError):
            session.role = "admin"

    def test_session_creation_with_valid_fields(self) -> None:
        """Session should be creatable with role and expires_at."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        session = Session(role="editor", expires_at=expires_at)
        self.assertEqual(session.role, "editor")
        self.assertEqual(session.expires_at, expires_at)


class CanEditCatalogTests(unittest.TestCase):
    """Tests for can_edit_catalog function (AC-2, AC-3, AC-4)."""

    def test_valid_editor_before_expiry_returns_true(self) -> None:
        """Valid editor session before expiry should return True (AC-2)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 11, 59, 59, tzinfo=timezone.utc)
        session = Session(role="editor", expires_at=expires_at)
        self.assertTrue(can_edit_catalog(session, now))

    def test_session_at_exact_expires_at_returns_false(self) -> None:
        """Session at exact expires_at moment should return False (AC-3)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        session = Session(role="editor", expires_at=expires_at)
        self.assertFalse(can_edit_catalog(session, now))

    def test_session_past_expires_at_returns_false(self) -> None:
        """Session past expires_at should return False."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 12, 0, 1, tzinfo=timezone.utc)
        session = Session(role="editor", expires_at=expires_at)
        self.assertFalse(can_edit_catalog(session, now))

    def test_role_editor_capitalized_returns_false(self) -> None:
        """role='Editor' (capitalized) should return False (AC-4)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 11, 0, 0, tzinfo=timezone.utc)
        session = Session(role="Editor", expires_at=expires_at)
        self.assertFalse(can_edit_catalog(session, now))

    def test_role_empty_string_returns_false(self) -> None:
        """role='' (empty string) should return False (AC-4)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 11, 0, 0, tzinfo=timezone.utc)
        session = Session(role="", expires_at=expires_at)
        self.assertFalse(can_edit_catalog(session, now))

    def test_role_admin_returns_false(self) -> None:
        """role='admin' should return False (AC-4)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 11, 0, 0, tzinfo=timezone.utc)
        session = Session(role="admin", expires_at=expires_at)
        self.assertFalse(can_edit_catalog(session, now))

    def test_naive_expires_at_raises_value_error(self) -> None:
        """Naive expires_at (no timezone) should raise ValueError (AC-5)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0)  # No tzinfo
        now = datetime(2025, 1, 1, 11, 0, 0, tzinfo=timezone.utc)
        session = Session(role="editor", expires_at=expires_at)
        with self.assertRaises(ValueError) as ctx:
            can_edit_catalog(session, now)
        self.assertIn("timezone-aware", str(ctx.exception))

    def test_naive_now_raises_value_error(self) -> None:
        """Naive now (no timezone) should raise ValueError (AC-5)."""
        expires_at = datetime(2025, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        now = datetime(2025, 1, 1, 11, 0, 0)  # No tzinfo
        session = Session(role="editor", expires_at=expires_at)
        with self.assertRaises(ValueError) as ctx:
            can_edit_catalog(session, now)
        self.assertIn("timezone-aware", str(ctx.exception))

    def test_tzinfo_without_an_offset_raises_value_error(self) -> None:
        """A tzinfo with no UTC offset is still naive, so it should raise ValueError (AC-5)."""
        for expires_tz, now_tz in (
            (NoOffset(), NoOffset()),
            (NoOffset(), timezone.utc),
            (timezone.utc, NoOffset()),
        ):
            with self.subTest(expires_tz=expires_tz, now_tz=now_tz):
                session = Session(
                    role="editor", expires_at=datetime(2025, 1, 1, 12, tzinfo=expires_tz)
                )
                with self.assertRaises(ValueError) as ctx:
                    can_edit_catalog(session, datetime(2025, 1, 1, 11, tzinfo=now_tz))
                self.assertIn("timezone-aware", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
