#!/usr/bin/env python3
from __future__ import annotations

from argparse import ArgumentParser
from datetime import datetime, timedelta
from pathlib import Path
import random


def build_line(ts: datetime, host: str, pid: int, user: str, ip: str) -> str:
    port = random.randint(32000, 65000)
    return f"{ts:%b %d %H:%M:%S} {host} sshd[{pid}]: Failed password for {user} from {ip} port {port} ssh2"


def main() -> None:
    parser = ArgumentParser(description="Generate sample sshd auth.log failures")
    parser.add_argument("--output", default="sample_data/auth.log")
    parser.add_argument("--baseline", type=int, default=40)
    parser.add_argument("--burst", type=int, default=18)
    parser.add_argument("--seed", type=int, default=1337)
    args = parser.parse_args()

    random.seed(args.seed)
    host = "ubuntu-victim"
    start = datetime(2026, 3, 17, 10, 0, 0)

    benign_ips = ["192.168.56.31", "192.168.56.32", "192.168.56.33"]
    burst_ip = "192.168.56.10"
    users = ["ubuntu", "root", "backup", "postgres", "admin", "guest"]

    lines: list[str] = []
    pid = 1000

    for i in range(args.baseline):
        ts = start + timedelta(seconds=i * random.randint(35, 95))
        ip = random.choice(benign_ips)
        user = random.choice(users)
        lines.append(build_line(ts, host, pid, user, ip))
        pid += 1

    burst_start = start + timedelta(minutes=45)
    for i in range(args.burst):
        ts = burst_start + timedelta(seconds=i * 10)
        user = random.choice(users)
        lines.append(build_line(ts, host, pid, user, burst_ip))
        pid += 1

    lines.sort()

    output_path = Path(args.output)
    with output_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    display_path = output_path.as_posix()
    try:
        display_path = output_path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        pass
    print(f"Wrote {len(lines)} lines to {display_path}")


if __name__ == "__main__":
    main()
