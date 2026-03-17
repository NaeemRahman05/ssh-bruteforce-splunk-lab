# Dashboard and Alert

## Dashboard Panels

1. Failed SSH attempts over time
2. Top source IPs by failed attempts
3. Threshold hits (>10 in 5m)

Dashboard XML:
- `splunk_app/SSH_BruteForce_Detection/default/data/ui/views/ssh_bruteforce_dashboard.xml`

## Alert Saved Search

Saved search config:
- `splunk_app/SSH_BruteForce_Detection/default/savedsearches.conf`

Recommended settings:
- Run every 5 minutes
- Alert when results > 0
- Severity: high
- Optional suppression window: 5 to 10 minutes
