# SSH Brute-Force Detection in Splunk

Portfolio-ready SOC project that demonstrates end-to-end detection engineering for SSH brute-force activity.

## What This Project Shows

- SIEM ingestion of Linux auth logs (`/var/log/auth.log`)
- Threat hunting in Splunk using SPL
- SSH brute-force threshold detection
- Dashboard and alert implementation
- Local testable validation logic with CI

## Repo Layout

- `docs/` step-by-step setup, attack simulation, SPL, and dashboard guide
- `splunk_app/SSH_BruteForce_Detection/` Splunk app artifacts
- `sample_data/auth.log` sample SSH failure data
- `src/ssh_bruteforce_detection/` local parser + detection logic
- `scripts/` helper scripts for generation and validation
- `tests/` automated tests

## Quick Start

```bash
cd /path/to/ssh-bruteforce-splunk-lab-v1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
python3 scripts/run_local_validation.py --log sample_data/auth.log --threshold 10 --window 300 --year 2026
```

## Core Splunk Detection SPL

```spl
index=linux_secure sourcetype=linux_secure process=sshd "Failed password"
| rex field=_raw "for (invalid user )?(?<target_user>\\S+)"
| rex field=_raw "from (?<src_ip>\\d+\\.\\d+\\.\\d+\\.\\d+)"
| bucket _time span=5m
| stats count as failed_attempts values(target_user) as targeted_users by _time, src_ip
| where failed_attempts > 10
| sort 0 - failed_attempts
```

## GitHub Push

```bash
git init
git add .
git commit -m "Initial SSH brute-force Splunk detection project"
```

## Smoke Test + Visual Artifacts

```bash
./scripts/smoke_test_artifacts.sh
python3 ./scripts/render_artifacts.py
```

See generated outputs in `artifacts/` (logs, screenshots, and walkthrough video).

## Ethics

Use only in an isolated, authorized lab environment.
