from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Session:
    """A user session with role and expiration."""

    role: str
    expires_at: datetime


def can_edit_catalog(session: Session, now: datetime) -> bool:
    """Check if session can edit catalog.

    Returns True if and only if:
    - session has timezone-aware expires_at (AC-2)
    - session.role is exactly 'editor' (AC-4)
    - now is strictly before session.expires_at (AC-3)

    Raises ValueError if session.expires_at or now is timezone-naive (AC-5).
    """
    if session.expires_at.utcoffset() is None:
        raise ValueError("session.expires_at must be timezone-aware")
    if now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    if session.role != "editor":
        return False
    return now < session.expires_at
