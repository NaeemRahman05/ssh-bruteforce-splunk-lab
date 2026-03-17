from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
import re
from typing import Iterable

FAILED_RE = re.compile(
    r"^(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+"
    r"(?P<host>\S+)\s+sshd\[(?P<pid>\d+)\]:\s+Failed password for "
    r"(?:(?:invalid user )?(?P<user>\S+))\s+from\s+(?P<src_ip>\d+\.\d+\.\d+\.\d+)"
)


@dataclass(frozen=True)
class FailedSSHEvent:
    ts: datetime
    host: str
    pid: int
    user: str
    src_ip: str
    raw: str


def _parse_ts(month: str, day: str, t: str, year: int) -> datetime:
    return datetime.strptime(f"{year} {month} {day} {t}", "%Y %b %d %H:%M:%S")


def parse_failed_event(line: str, *, year: int) -> FailedSSHEvent | None:
    match = FAILED_RE.search(line)
    if not match:
        return None
    data = match.groupdict()
    return FailedSSHEvent(
        ts=_parse_ts(data["month"], data["day"], data["time"], year),
        host=data["host"],
        pid=int(data["pid"]),
        user=data["user"],
        src_ip=data["src_ip"],
        raw=line.rstrip("\n"),
    )


def extract_failed_events(lines: Iterable[str], *, year: int) -> list[FailedSSHEvent]:
    events: list[FailedSSHEvent] = []
    for line in lines:
        event = parse_failed_event(line, year=year)
        if event:
            events.append(event)
    return events


def detect_bruteforce(
    events: Iterable[FailedSSHEvent],
    *,
    threshold: int = 10,
    window_seconds: int = 300,
) -> dict[str, int]:
    """Return IP->peak failed attempts where peak exceeds threshold in rolling window."""
    by_ip: dict[str, list[datetime]] = defaultdict(list)
    for event in sorted(events, key=lambda e: e.ts):
        by_ip[event.src_ip].append(event.ts)

    suspicious: dict[str, int] = {}
    for ip, timestamps in by_ip.items():
        left = 0
        peak = 0
        for right in range(len(timestamps)):
            while (timestamps[right] - timestamps[left]).total_seconds() > window_seconds:
                left += 1
            peak = max(peak, right - left + 1)
        if peak > threshold:
            suspicious[ip] = peak

    return suspicious
