from __future__ import annotations

from sexagenary import get_ganzhi


def ganzhi_text(stem: str, branch: str) -> str:
    return f"{stem} {branch}"


def ganzhi_details_for_timestamp(dt, *, day_boundary="zi"):
    local_dt = dt if dt.tzinfo is not None else dt.astimezone()
    offset = local_dt.utcoffset()
    tz_offset = offset.total_seconds() / 3600 if offset is not None else 0.0
    return get_ganzhi(
        local_dt.year, local_dt.month, local_dt.day,
        local_dt.hour, local_dt.minute,
        tz_offset=tz_offset, day_boundary=day_boundary,
    )


def ganzhi_for_timestamp(dt, *, day_boundary="zi"):
    cal = ganzhi_details_for_timestamp(dt, day_boundary=day_boundary)

    def pair(key: str) -> tuple[str, str]:
        stem, branch = cal[key].split()
        return stem, branch

    return {
        "year": pair("nam"),
        "month": pair("thang"),
        "day": pair("ngay"),
        "hour": pair("gio"),
    }
