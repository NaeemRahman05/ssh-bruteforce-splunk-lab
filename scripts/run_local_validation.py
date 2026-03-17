#!/usr/bin/env python3
from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ssh_bruteforce_detection.detection import detect_bruteforce, extract_failed_events


def main() -> None:
    parser = ArgumentParser(description="Validate brute-force detection against auth.log")
    parser.add_argument("--log", required=True, help="Path to auth.log")
    parser.add_argument("--threshold", type=int, default=10)
    parser.add_argument("--window", type=int, default=300)
    parser.add_argument("--year", type=int, default=2026)
    args = parser.parse_args()

    with open(args.log, "r", encoding="utf-8") as f:
        events = extract_failed_events(f, year=args.year)

    suspicious = detect_bruteforce(events, threshold=args.threshold, window_seconds=args.window)

    print(f"Parsed failed SSH events: {len(events)}")
    if not suspicious:
        print("No suspicious IPs detected.")
        return

    print("Suspicious IPs detected:")
    for ip, peak in sorted(suspicious.items(), key=lambda kv: kv[1], reverse=True):
        print(f"  - {ip}: peak {peak} attempts in {args.window}s (threshold>{args.threshold})")


if __name__ == "__main__":
    main()
