# Lab Setup (VirtualBox/VMware)

## Topology

- Attacker VM: Kali Linux (`192.168.56.10`)
- Victim/SIEM VM: Ubuntu Server + Splunk (`192.168.56.20`)
- Network mode: Host-only / isolated internal network

## 1) Ubuntu Victim Baseline

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y openssh-server ufw
sudo systemctl enable --now ssh
sudo ufw allow 22/tcp
sudo ufw enable
```

Check logs:

```bash
sudo tail -f /var/log/auth.log
```

## 2) Install Splunk Enterprise (Free)

```bash
sudo dpkg -i splunk-*.deb
sudo /opt/splunk/bin/splunk enable boot-start --accept-license --answer-yes --no-prompt
sudo /opt/splunk/bin/splunk start
```

Open: `http://192.168.56.20:8000`

## 3) Ingest `/var/log/auth.log`

Option A (UI):
- Settings -> Add Data -> Files & Directories
- Path: `/var/log/auth.log`
- Sourcetype: `linux_secure`
- Index: `linux_secure`

Option B (config files):
- Use `splunk_app/SSH_BruteForce_Detection/local/inputs.conf`
- Restart Splunk

## 4) Validate Ingestion

```spl
index=linux_secure sourcetype=linux_secure sshd
| head 20
```
