"""The sentence of each audit code, in plain words (IAM-062). A page renders the sentence from the
code and the values of the row, so a reworded sentence changes old rows too.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, Final

from qapro.db import audit_codes as c

# The words of each role in a sentence. A test compares the keys with the roles of the auth layer.
ROLE_WORDS: Final[dict[str, str]] = {
    "administrator": "administrator",
    "test_lead": "test lead",
    "tester": "tester",
    "viewer": "viewer",
}

AREA_LABELS: Final[dict[str, str]] = {
    "sign_in": "Sign-in",
    "members": "Members",
    "access": "Refusals",
}


def _role(value: object) -> str:
    return ROLE_WORDS.get(str(value), "unknown role")


def _text(detail: Mapping[str, Any], key: str) -> str:
    value = detail.get(key)
    return str(value) if value is not None else "unknown"


Sentence = Callable[[Mapping[str, Any], str | None], str]

SENTENCES: Final[dict[str, Sentence]] = {
    c.SIGNED_IN: lambda d, s: "Signed in.",
    c.SIGN_IN_REFUSED_ENDED: lambda d, s: "Was refused the sign-in: the access had ended.",
    c.SIGN_IN_REFUSED_NO_ROLE: lambda d, s: (
        f"Was refused the sign-in as {_text(d, 'user_name')}: no role in the portal."
    ),
    c.SIGN_IN_REFUSED_SECOND_FACTOR: lambda d, s: (
        f"Was asked to sign in once more as {_text(d, 'user_name')}, with the one-time code."
    ),
    c.SIGNED_OUT: lambda d, s: "Signed out.",
    c.SESSION_ENDED_NO_ROLE: lambda d, s: "Lost the session: the account no longer has a role in the portal.",
    c.MEMBER_CREATED: lambda d, s: f"Signed in for the first time, as {_role(d.get('role'))}.",
    c.ROLE_CHANGED: lambda d, s: (
        f"Changed the role of {s or 'a member'} from {_role(d.get('old'))} to {_role(d.get('new'))}."
    ),
    c.ACCESS_ENDED: lambda d, s: f"Ended the access of {s or 'a member'}.",
    c.PAGE_REFUSED: lambda d, s: f"Was refused {_text(d, 'path')}: it needs {_text(d, 'needs')}.",
}


def sentence(action: str, detail: Mapping[str, Any], subject_name: str | None) -> str:
    render = SENTENCES.get(action)
    if render is None:
        return f"Recorded the event {action}."
    return render(detail, subject_name)
