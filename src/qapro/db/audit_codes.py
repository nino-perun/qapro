"""The codes of the audit, by area (IAM-063). The sentences live in qapro.domain.audit."""

from __future__ import annotations

from typing import Final

SIGNED_IN: Final = "signed_in"
SIGN_IN_REFUSED_ENDED: Final = "sign_in_refused_ended"
SIGN_IN_REFUSED_NO_ROLE: Final = "sign_in_refused_no_role"
SIGN_IN_REFUSED_SECOND_FACTOR: Final = "sign_in_refused_second_factor"
SIGNED_OUT: Final = "signed_out"
SESSION_ENDED_NO_ROLE: Final = "session_ended_no_role"
MEMBER_CREATED: Final = "member_created"
ROLE_CHANGED: Final = "role_changed"
ACCESS_ENDED: Final = "access_ended"
PAGE_REFUSED: Final = "page_refused"

AREAS: Final[dict[str, tuple[str, ...]]] = {
    "sign_in": (
        SIGNED_IN,
        SIGN_IN_REFUSED_ENDED,
        SIGN_IN_REFUSED_NO_ROLE,
        SIGN_IN_REFUSED_SECOND_FACTOR,
        SIGNED_OUT,
        SESSION_ENDED_NO_ROLE,
    ),
    "members": (MEMBER_CREATED, ROLE_CHANGED, ACCESS_ENDED),
    "access": (PAGE_REFUSED,),
}

ALL_CODES: Final = tuple(code for codes in AREAS.values() for code in codes)
