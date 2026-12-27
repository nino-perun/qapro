"""ARC-080: the portal's INFO lines reach the log with the member and the route."""

from __future__ import annotations

import io
import logging

from qapro.web import logs


def test_a_line_names_the_member_and_the_route() -> None:
    logs.configure()
    stream = io.StringIO()
    handler = logging.getLogger("qapro").handlers[0]
    assert isinstance(handler, logging.StreamHandler)
    handler.setStream(stream)
    logging.getLogger("qapro.web.routes.auth").info("sign-in failed: x", extra={"route": "/auth/callback"})
    logging.getLogger("qapro.auth.gate").info("session ended", extra={"member_id": 7})
    lines = stream.getvalue().splitlines()
    assert lines == [
        "INFO qapro.web.routes.auth member=- route=/auth/callback: sign-in failed: x",
        "INFO qapro.auth.gate member=7 route=-: session ended",
    ]
