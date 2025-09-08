from __future__ import annotations

import datetime as _dt


def now_ms() -> int:
    return int(_dt.datetime.now(_dt.timezone.utc).timestamp() * 1000)


def to_datetime(ms: int) -> _dt.datetime:
    return _dt.datetime.utcfromtimestamp(ms / 1000.0).replace(tzinfo=_dt.timezone.utc)


__all__ = ["now_ms", "to_datetime"]
