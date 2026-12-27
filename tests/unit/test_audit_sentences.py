"""IAM-062, IAM-063, IAM-065."""

from __future__ import annotations

import re

from qapro.auth.rights import ROLES
from qapro.db.audit_codes import ALL_CODES, AREAS
from qapro.domain.audit import AREA_LABELS, ROLE_WORDS, SENTENCES, sentence

SECRET_WORDS = re.compile(r"password|token|secret|one-time code value|cookie|session id", re.IGNORECASE)


def test_every_code_has_one_sentence() -> None:
    assert set(SENTENCES) == set(ALL_CODES)
    assert len(ALL_CODES) == len(set(ALL_CODES))
    assert set(AREA_LABELS) == set(AREAS)


def test_role_words_cover_every_role() -> None:
    assert set(ROLE_WORDS) == set(ROLES)


def test_no_sentence_speaks_of_a_secret() -> None:
    detail = {
        "role": "tester",
        "old": "viewer",
        "new": "tester",
        "user_name": "lina",
        "path": "/x",
        "needs": "y",
    }
    for code in ALL_CODES:
        text = sentence(code, detail, "Lina Haddad")
        assert not SECRET_WORDS.search(text), (code, text)
        assert not SECRET_WORDS.search(code), code


def test_sentences_render_their_values() -> None:
    assert sentence("role_changed", {"old": "viewer", "new": "test_lead"}, "Mira Kovač") == (
        "Changed the role of Mira Kovač from viewer to test lead."
    )
    assert sentence("page_refused", {"path": "/members", "needs": "the role administrator"}, None) == (
        "Was refused /members: it needs the role administrator."
    )
    assert sentence("unknown_code", {}, None) == "Recorded the event unknown_code."
