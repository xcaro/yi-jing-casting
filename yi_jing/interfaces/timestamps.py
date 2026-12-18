"""Parse command-line timestamps without silently normalizing or truncating fields."""

import re
from datetime import datetime


# fromisoformat accepts arbitrary date/time separators, normalizes invalid
# offset minutes and truncates fractional seconds beyond six digits.
_TIMESTAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?::\d{2}(?:[.,]\d{1,6})?)?"
    r"(?:Z|[+-]\d{2}(?::?[0-5]\d)?)?"
)


def parse_timestamp(text: str) -> datetime:
    if not _TIMESTAMP.fullmatch(text):
        raise ValueError("Ngày/giờ không hợp lệ")
    return datetime.fromisoformat(text.replace("Z", "+00:00"))
