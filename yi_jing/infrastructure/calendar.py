from __future__ import annotations

from datetime import datetime

from yi_jing.domain.models import CalendarContext, StemBranch
from yi_jing.infrastructure.sexagenary import get_ganzhi


def ganzhi_details_for_timestamp(dt, *, day_boundary="zi"):
    local_dt = dt if dt.utcoffset() is not None else dt.astimezone()
    return get_ganzhi(
        local_dt.year,
        local_dt.month,
        local_dt.day,
        local_dt.hour,
        local_dt.minute,
        second=local_dt.second,
        microsecond=local_dt.microsecond,
        tz_offset=local_dt.utcoffset().total_seconds() / 3600,
        day_boundary=day_boundary,
    )


def ganzhi_for_timestamp(dt, *, day_boundary="zi"):
    calendar = ganzhi_details_for_timestamp(dt, day_boundary=day_boundary)

    def pair(key: str) -> tuple[str, str]:
        stem, branch = calendar[key].split()
        return stem, branch

    return {
        "year": pair("nam"),
        "month": pair("thang"),
        "day": pair("ngay"),
        "hour": pair("gio"),
    }


class SwissEphemerisCalendarProvider:
    """Translate a timestamp into the calendar context used by the domain."""

    def for_timestamp(self, dt: datetime, *, day_boundary: str = "zi") -> CalendarContext:
        details = ganzhi_details_for_timestamp(dt, day_boundary=day_boundary)

        def pair(key: str) -> StemBranch:
            return StemBranch(*details[key].split())

        return CalendarContext(
            year=pair("nam"),
            month=pair("thang"),
            day=pair("ngay"),
            hour=pair("gio"),
            input_text=details["input"],
            current_term=details["tiet_khi_hien_tai"],
            day_boundary=day_boundary,
        )
