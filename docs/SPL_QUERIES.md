# SPL Queries

## Base Hunt

```spl
index=linux_secure sourcetype=linux_secure process=sshd "Failed password"
| rex field=_raw "from (?<src_ip>\\d+\\.\\d+\\.\\d+\\.\\d+)"
| stats count as failed_attempts by src_ip
| sort - failed_attempts
```

## Threshold Detection (>10 in 5 minutes)

```spl
index=linux_secure sourcetype=linux_secure process=sshd "Failed password"
| rex field=_raw "for (invalid user )?(?<target_user>\\S+)"
| rex field=_raw "from (?<src_ip>\\d+\\.\\d+\\.\\d+\\.\\d+)"
| bucket _time span=5m
| stats count as failed_attempts values(target_user) as targeted_users dc(target_user) as unique_users by _time, src_ip
| where failed_attempts > 10
| sort 0 - failed_attempts
```

## Correlate Failures + Success (Possible Compromise)

```spl
index=linux_secure sourcetype=linux_secure process=sshd ("Failed password" OR "Accepted password")
| rex field=_raw "from (?<src_ip>\\d+\\.\\d+\\.\\d+\\.\\d+)"
| eval event_type=case(match(_raw,"Failed password"),"failed",match(_raw,"Accepted password"),"success")
| bucket _time span=10m
| stats count(eval(event_type="failed")) as failed count(eval(event_type="success")) as success values(user) as users by _time, src_ip
| where failed > 10 OR (failed > 5 AND success > 0)
| sort 0 - _time
```
