"""UX-014: dates and times."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

from qapro.web.render import Renderer, format_clock, format_date, format_time, role_label


def test_dates_are_written_out() -> None:
    assert format_date(datetime(2026, 12, 3, 23, 30, tzinfo=UTC)) == "3 December 2026"


def test_times_are_in_utc_and_say_so() -> None:
    plus4 = timezone(timedelta(hours=4))
    assert format_time(datetime(2026, 12, 4, 2, 5, tzinfo=plus4)) == "3 December 2026, 22:05 UTC"


def test_the_clock_of_a_time_column_is_in_utc() -> None:
    plus4 = timezone(timedelta(hours=4))
    assert format_clock(datetime(2026, 12, 4, 2, 5, tzinfo=plus4)) == "22:05"


def test_the_audit_table_shows_date_and_hour_of_the_same_utc_moment() -> None:
    """A time read in another zone shows in UTC, so the date and the hour never come from two days."""
    plus4 = timezone(timedelta(hours=4))
    row = {"at": datetime(2026, 12, 28, 2, 5, tzinfo=plus4), "actor": "Lina", "sentence": "Signed in."}
    html = Renderer().env.get_template("_audit_table.html").render(rows=[row])
    assert "27 December 2026, 22:05" in html


def test_role_labels() -> None:
    assert role_label("test_lead") == "Test lead"


def test_a_misspelt_variable_is_an_error() -> None:
    import pytest
    from jinja2 import UndefinedError

    from qapro.web.render import build_environment

    env = build_environment()
    with pytest.raises(UndefinedError):
        env.from_string("{{ principl }}").render(principal=None)


def test_values_are_escaped() -> None:
    from qapro.web.render import build_environment

    env = build_environment()
    assert env.from_string("{{ name }}").render(name="<b>x</b>") == "&lt;b&gt;x&lt;/b&gt;"
    assert (
        env.get_template("error.html")
        .render(principal=None, nav=[], active="", csrf_token="", sentence="<i>")
        .count("&lt;i&gt;")
        == 1
    )
