# Security & Privacy Scan Report

Date: 2026-03-17  
Repository: `ssh-bruteforce-splunk-lab-v1` (local workspace)  
Scope: secrets/tokens, personal data, absolute personal paths, sensitive metadata, and lightweight dependency/code safety checks.

## Overall Risk (Current State)

`LOW` after remediation.

## Findings

1. `MEDIUM` (resolved): Absolute personal filesystem paths and username leakage in public-facing docs/artifacts.
- Impact: Exposed local username and workstation path metadata.
- Previously observed in:
  - `README.md`
  - `docs/TUTOR_PLAN_BETA.md`
  - `artifacts/videos/ffmpeg_input.txt`
  - `artifacts/logs/generation.log`
  - Generator behavior in `scripts/smoke_test_artifacts.sh` and `scripts/render_artifacts.py`
- Remediation: Replaced absolute personal paths with portable placeholders/relative paths; updated scripts to avoid regenerating absolute-path metadata.

2. `LOW`: No hardcoded secrets/tokens detected in repository text files.
- Checked for common patterns including API keys, GitHub/Slack/OpenAI-style tokens, private key blocks, auth headers, and credential assignments.
- Result: no matches after filtering out environment/vendor cache files.

3. `LOW`: No sensitive key/cert files found in repo tree.
- Checked for `.env`, private key/cert/keystore-like files (`*.pem`, `*.key`, `id_rsa*`, `*.p12`, `*.kdbx`).
- Result: none found.

## Commands Used

```bash
# inventory / context
pwd && ls -la
find . -maxdepth 3 -type d | sort
rg --files

# secret/token/privacy path scans (focused; excluding .venv/cache/pyc)
rg -n --hidden -S -g '!.venv/**' -g '!**/__pycache__/**' -g '!*.pyc' \
  "(AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|api[_-]?key\\s*[=:]|client[_-]?secret\\s*[=:]|access[_-]?token\\s*[=:]|refresh[_-]?token\\s*[=:]|password\\s*[=:]\\s*\\S+)" .
rg -n --hidden -S -g '!.venv/**' -g '!**/__pycache__/**' -g '!*.pyc' \
  '(<local_username>|/Users/|/home/|C:\\Users\\)' .
rg -n --hidden -S -g '!.venv/**' -g '!**/__pycache__/**' -g '!*.pyc' \
  '(token=|apikey=|api_key=|secret=|Authorization:|Bearer\\s+[A-Za-z0-9._-]+|BEGIN\\s+[A-Z ]*PRIVATE KEY)' .
find . -maxdepth 3 -type f \( -name '.env' -o -name '*.pem' -o -name '*.key' -o -name 'id_rsa*' -o -name '*.p12' -o -name '*.kdbx' \)

# lightweight safety checks
./.venv/bin/python -m pip check
PYTHONPATH=src ./.venv/bin/pytest -q
./.venv/bin/python -m compileall -q src scripts tests
./.venv/bin/python -m pip install --quiet pip-audit
./.venv/bin/pip-audit -r requirements-dev.txt
```

## Files Changed

- `README.md`
- `docs/TUTOR_PLAN_BETA.md`
- `artifacts/videos/ffmpeg_input.txt`
- `artifacts/logs/generation.log`
- `scripts/smoke_test_artifacts.sh`
- `scripts/render_artifacts.py`
- `scripts/generate_auth_log.py`
- `docs/SECURITY_PRIVACY_SCAN.md` (this report)

## Safety Check Results

- `pip check`: `No broken requirements found.`
- `pytest -q`: `4 passed in 0.01s`
- `compileall`: success (no syntax errors)
- `pip-audit -r requirements-dev.txt`: `No known vulnerabilities found`

## Notes / Residual Risk

- This directory is not currently a Git repository (`.git` missing), so tracked/untracked status could not be validated via Git metadata.
- Binary artifacts (for example `artifacts/videos/smoke_test_walkthrough.mp4`) were not deeply content-inspected for embedded metadata; this is a residual low risk if binaries are published externally.
