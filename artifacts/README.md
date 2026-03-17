# Smoke Test Artifacts

Generated on: 2026-03-17

## Contents

- `logs/` raw smoke-test command outputs
- `screenshots/` visual proof images rendered from smoke-test logs
- `videos/smoke_test_walkthrough.mp4` short walkthrough video (slideshow of smoke-test screenshots)
- `generated_auth.log` synthetic auth log generated during test

## Reproduce

From repo root:

```bash
./scripts/smoke_test_artifacts.sh
python3 ./scripts/render_artifacts.py
```

## What Passed

- `pytest -q` -> 4 tests passed
- Local validation on baseline sample log detected suspicious IP `192.168.56.10`
- Local validation on generated log detected suspicious IP `192.168.56.10`

## Functional Interpretation

These artifacts validate:
1. Detection parser correctly extracts failed SSH login events.
2. Threshold logic flags >10 attempts in a 5-minute window.
3. End-to-end local smoke flow works repeatedly with deterministic generated data.

## Notes

This environment cannot run the full Splunk web UI + VM attack path directly, so these artifacts prove the local detection pipeline and test harness. Use `docs/LAB_SETUP.md` + `docs/ATTACK_SIMULATION.md` to run the full VM/Splunk visual demo.
