# Attack Simulation (Controlled Lab)

Only run this in your own isolated lab.

## Generate Failed SSH Events from Kali

Create a small test wordlist:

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

Run Hydra against the Ubuntu lab VM:

```bash
hydra -l ubuntu -P weak_passwords.txt ssh://192.168.56.20 -t 4 -V
```

## Verify Log Evidence on Ubuntu

```bash
sudo grep "Failed password" /var/log/auth.log | tail -n 20
```

## Verify Evidence in Splunk

```spl
index=linux_secure sourcetype=linux_secure "Failed password"
| stats count by host
```
