"""Logging of the portal (ARC-080): each line names the event, the member and the route.

uvicorn configures only its own loggers, so without this the portal's INFO lines, such as the
reason a sign-in failed, would be dropped. A line never holds a token, a password, a session
identifier, a database address or the body of a file; callers pass identifiers only.
"""

from __future__ import annotations

import logging
from typing import Final

FORMAT: Final = "%(levelname)s %(name)s member=%(member_id)s route=%(route)s: %(message)s"


class _Defaults(logging.Filter):
    """Give every record the fields of the format, so a line without them still prints."""

    def filter(self, record: logging.LogRecord) -> bool:
        for name in ("member_id", "route"):
            if not hasattr(record, name):
                setattr(record, name, "-")
        return True


def configure(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(FORMAT))
    handler.addFilter(_Defaults())
    portal = logging.getLogger("qapro")
    portal.handlers[:] = [handler]
    portal.setLevel(level)
    portal.propagate = False
