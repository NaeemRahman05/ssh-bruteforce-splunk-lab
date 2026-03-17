from ssh_bruteforce_detection.detection import detect_bruteforce, extract_failed_events, parse_failed_event
from datetime import datetime, timedelta


def test_parse_single_line() -> None:
    line = "Mar 17 10:45:10 ubuntu-victim sshd[1101]: Failed password for ubuntu from 192.168.56.10 port 41401 ssh2"
    event = parse_failed_event(line, year=2026)
    assert event is not None
    assert event.src_ip == "192.168.56.10"
    assert event.user == "ubuntu"
    assert event.pid == 1101


def test_parse_invalid_user_line() -> None:
    line = "Mar 17 10:03:59 ubuntu-victim sshd[1012]: Failed password for invalid user test from 192.168.56.33 port 48111 ssh2"
    event = parse_failed_event(line, year=2026)
    assert event is not None
    assert event.user == "test"


def test_threshold_detection_triggers() -> None:
    start = datetime(2026, 3, 17, 10, 45, 0)
    lines = []
    for i in range(11):
        ts = start + timedelta(seconds=i * 10)
        lines.append(
            f"{ts:%b %d %H:%M:%S} ubuntu-victim sshd[{1100+i}]: Failed password for root from 192.168.56.10 port 41{i:03d} ssh2"
        )
    events = extract_failed_events(lines, year=2026)
    suspicious = detect_bruteforce(events, threshold=10, window_seconds=300)
    assert suspicious["192.168.56.10"] == 11


def test_threshold_detection_no_trigger() -> None:
    lines = [
        "Mar 17 10:00:00 ubuntu-victim sshd[2001]: Failed password for ubuntu from 192.168.56.31 port 44000 ssh2",
        "Mar 17 10:02:00 ubuntu-victim sshd[2002]: Failed password for ubuntu from 192.168.56.31 port 44001 ssh2",
        "Mar 17 10:04:00 ubuntu-victim sshd[2003]: Failed password for ubuntu from 192.168.56.31 port 44002 ssh2",
    ]
    events = extract_failed_events(lines, year=2026)
    suspicious = detect_bruteforce(events, threshold=10, window_seconds=300)
    assert suspicious == {}
