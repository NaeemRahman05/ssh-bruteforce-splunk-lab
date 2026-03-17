# Beta Tutoring Guide: Build an SSH Brute-Force Detection Lab in Splunk

This guide is for Beta to build a portfolio-ready SOC project from scratch, not just copy commands.

## End Goal

By the end, Beta will be able to show:

1. Linux auth log collection into Splunk.
2. Detection logic for SSH brute-force behavior (>10 failed logins in 5 minutes from one source IP).
3. A working dashboard and alert.
4. Local Python validation with tests.
5. Clear evidence and write-up suitable for a cybersecurity portfolio.

## Prerequisites

1. Basic Linux terminal comfort (`cd`, `ls`, `cat`, `sudo`).
2. Virtualization (VirtualBox or VMware).
3. Two VMs (or equivalent isolated hosts):
- Kali attacker: `192.168.56.10`
- Ubuntu victim + Splunk: `192.168.56.20`
4. Python 3.10+.
5. Ethical use only in your own isolated lab.

## Project Snapshot (What We Are Building)

1. Data source: `/var/log/auth.log` on Ubuntu.
2. Splunk index and sourcetype: `linux_secure`.
3. Detection signal: bursts of failed SSH passwords.
4. Local code:
- Parser and detection: `src/ssh_bruteforce_detection/detection.py`
- Validation CLI: `scripts/run_local_validation.py`
- Tests: `tests/test_detection.py`

## Stage 1: Environment and Repo Bootstrap

### Lesson Objective

Set up a reproducible workspace and verify local tests pass.

### Steps

1. Clone or copy the project into your workspace.
2. Create and activate virtual environment.
3. Install dev dependencies.
4. Run tests.

```bash
cd /path/to/ssh-bruteforce-splunk-lab-v1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
```

### Checkpoint

Expected output pattern:

```text
....                                                                     [100%]
4 passed in <time>
```

### Common Mistakes

1. Wrong directory when running commands.
- Fix: run `pwd` and confirm you are in `.../ssh-bruteforce-splunk-lab-v1`.
2. Not activating `.venv`.
- Fix: run `source .venv/bin/activate` before `pip` and `pytest`.
3. Using system Python with old package versions.
- Fix: verify with `python --version` and `which python`.

## Stage 2: Understand and Validate Detection Logic Locally

### Lesson Objective

Learn exactly how brute-force logic is computed before touching Splunk.

### Concepts to Teach Beta

1. Parse only SSH failed-password lines.
2. Extract `timestamp`, `user`, and `src_ip`.
3. Group by IP and compute peak attempts in a rolling 300-second window.
4. Trigger only when `peak > threshold`.

### Steps

1. Run local validation on provided sample log.
2. Confirm suspicious IP and peak count.

```bash
cd /path/to/ssh-bruteforce-splunk-lab-v1
PYTHONPATH=src python3 scripts/run_local_validation.py --log sample_data/auth.log --threshold 10 --window 300 --year 2026
```

### Checkpoint

Expected output:

```text
Parsed failed SSH events: 16
Suspicious IPs detected:
  - 192.168.56.10: peak 13 attempts in 300s (threshold>10)
```

### Common Mistakes

1. `ModuleNotFoundError: No module named 'ssh_bruteforce_detection'`.
- Fix: prepend `PYTHONPATH=src` or install package editable with `pip install -e .`.
2. Wrong year when parsing syslog-style timestamps.
- Fix: pass `--year 2026` for the included sample.
3. Confusing `>` with `>=`.
- Fix: this project intentionally alerts only when attempts are strictly greater than threshold.

## Stage 3: Build the Lab and Ingest Linux Auth Logs into Splunk

### Lesson Objective

Get reliable telemetry into Splunk first, because no detection works without correct ingestion.

### Steps

1. On Ubuntu victim VM:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y openssh-server ufw
sudo systemctl enable --now ssh
sudo ufw allow 22/tcp
sudo ufw enable
```

2. Install and start Splunk Enterprise (free is fine):

```bash
sudo dpkg -i splunk-*.deb
sudo /opt/splunk/bin/splunk enable boot-start --accept-license --answer-yes --no-prompt
sudo /opt/splunk/bin/splunk start
```

3. Ingest `/var/log/auth.log` into Splunk with:
- Index: `linux_secure`
- Sourcetype: `linux_secure`

4. Validate ingestion in Splunk Search:

```spl
index=linux_secure sourcetype=linux_secure sshd
| head 20
```

### Checkpoint

1. Splunk UI loads at `http://192.168.56.20:8000`.
2. Search returns SSH auth events (not zero results).
3. Events include raw lines similar to `Failed password for ... from ...`.

### Common Mistakes

1. Splunk running but data not ingested.
- Fix: verify monitor input path is exactly `/var/log/auth.log`.
2. Sourcetype mismatch (`syslog` vs `linux_secure`).
- Fix: force sourcetype to `linux_secure` during onboarding.
3. Looking at wrong time range.
- Fix: use Last 24 hours or All time while validating.

## Stage 4: Simulate Controlled Attack Traffic

### Lesson Objective

Generate realistic failed SSH logins so detection has ground truth.

### Steps

1. Create small wordlist on Kali:

```bash
cat > weak_passwords.txt <<'LIST'
password
Password123
admin
qwerty
letmein
ubuntu
kali
welcome1
LIST
```

2. Run Hydra in isolated lab only:

```bash
hydra -l ubuntu -P weak_passwords.txt ssh://192.168.56.20 -t 4 -V
```

3. Validate evidence on Ubuntu:

```bash
sudo grep "Failed password" /var/log/auth.log | tail -n 20
```

4. Validate evidence in Splunk:

```spl
index=linux_secure sourcetype=linux_secure "Failed password"
| stats count by host
```

### Checkpoint

1. Ubuntu log shows fresh failed password entries from attacker IP.
2. Splunk count increases after simulation.
3. At least one source IP appears repeatedly in short time windows.

### Common Mistakes

1. Testing against wrong target IP.
- Fix: confirm victim is `192.168.56.20`.
2. SSH service down on victim.
- Fix: `sudo systemctl status ssh` and start if needed.
3. Network mode not isolated/shared correctly.
- Fix: ensure both VMs are on same host-only/internal network.

## Stage 5: Build Detection Queries, Dashboard, and Alert

### Lesson Objective

Translate hypothesis into SPL detection content that is visible and actionable.

### Detection SPL (Core Rule)

```spl
index=linux_secure sourcetype=linux_secure process=sshd "Failed password"
| rex field=_raw "for (invalid user )?(?<target_user>\\S+)"
| rex field=_raw "from (?<src_ip>\\d+\\.\\d+\\.\\d+\\.\\d+)"
| bucket _time span=5m
| stats count as failed_attempts values(target_user) as targeted_users by _time, src_ip
| where failed_attempts > 10
| sort 0 - failed_attempts
```

### Dashboard Panels to Build

1. Failed SSH attempts over time (`timechart`).
2. Top source IPs by failed attempts (`stats count by src_ip`).
3. Threshold hits (>10 in 5m).

### Alert Settings

1. Schedule: every 5 minutes.
2. Trigger: number of results greater than 0.
3. Severity: high.
4. Optional suppression: 5-10 minutes.

### Checkpoint

1. Dashboard renders all 3 panels without SPL errors.
2. Brute-force table includes attacker IP when simulation is run.
3. Alert fires when threshold condition is met.

### Common Mistakes

1. Incorrect regex extraction in `rex`.
- Fix: test extraction first with a `| table _raw src_ip target_user` debug query.
2. Using wrong bucket span.
- Fix: keep `span=5m` to match detection requirement.
3. Alert never triggers due to time window mismatch.
- Fix: set earliest `-5m`, latest `now` for scheduled search.

## Stage 6: Portfolio Packaging and Storytelling

### Lesson Objective

Turn technical work into recruiter-readable proof.

### Deliverables Beta Must Produce

1. One-page project summary:
- Problem statement.
- Lab architecture.
- Detection logic.
- Validation evidence.
- Lessons learned and false positive considerations.
2. Screenshots:
- Ingestion evidence.
- SPL detection results.
- Dashboard.
- Alert trigger history.
3. Short demo script (2-4 minutes):
- Simulate attack.
- Show logs.
- Show Splunk detection firing.
4. Git history with meaningful commits per stage.

### Checkpoint

1. A reviewer can understand your value in under 5 minutes.
2. Evidence ties cleanly from attack -> logs -> SPL -> alert.
3. You can explain why thresholding/windowing were chosen.

### Common Mistakes

1. Portfolio shows screenshots but no reasoning.
- Fix: add concise decision notes and tradeoffs.
2. No mention of limitations.
- Fix: include known blind spots (distributed low-and-slow attempts, log gaps).
3. No reproducibility.
- Fix: include exact setup and run commands.

## 7-Day Practice Plan (Beginner-Friendly but Serious)

1. Day 1: Foundations and setup.
- Build VMs, install dependencies, run `pytest -q`.
- Output goal: screenshot of passing tests and running Splunk instance.
2. Day 2: Parsing and detection logic.
- Walk through parser fields and rolling-window threshold behavior.
- Output goal: successful local validation command with expected suspicious IP.
3. Day 3: Ingestion hardening.
- Configure index/sourcetype and verify stable event flow.
- Output goal: query showing SSH events in `linux_secure` index.
4. Day 4: Attack simulation and evidence chain.
- Run controlled Hydra attempt and correlate source IP in logs.
- Output goal: side-by-side evidence (Ubuntu log + Splunk results).
5. Day 5: Detection tuning.
- Implement base hunt + threshold SPL; test small threshold changes.
- Output goal: table showing threshold hits and impacted users.
6. Day 6: Dashboard and alerting.
- Build 3-panel dashboard and saved alert; run end-to-end test.
- Output goal: screenshot/video of alert trigger after simulation.
7. Day 7: Portfolio finalization and mock interview.
- Publish README notes, architecture diagram, and demo narrative.
- Output goal: final project package and 10-question self-QA sheet.

## Final Evaluation Rubric for Beta

1. Technical correctness: Can Beta reliably detect >10 failed SSH attempts in 5 minutes?
2. Operational clarity: Can Beta prove ingestion, parsing, detection, and alert flow?
3. Communication quality: Can Beta explain design choices and limitations simply?
4. Portfolio readiness: Could a hiring manager understand impact quickly?

## Quick Command Reference

```bash
# tests
pytest -q

# local validation
PYTHONPATH=src python3 scripts/run_local_validation.py --log sample_data/auth.log --threshold 10 --window 300 --year 2026

# optional sample log generation
python3 scripts/generate_auth_log.py --output sample_data/auth.log --baseline 40 --burst 18 --seed 1337
```

Use this as a coaching playbook: teach each stage, verify each checkpoint, and do not advance until evidence is captured.
