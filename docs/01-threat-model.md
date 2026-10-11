# Threat Model

## Protected assets

- Administrative access to network devices and firewalls
- Routing, switching and DHCP infrastructure
- Internal user and server networks
- DMZ services and application data
- Security logs and monitoring pipeline
- Configuration backups and automation files

## Threat actors

- External attacker targeting the DMZ
- Compromised internal workstation
- Malicious or careless guest/IoT device
- Unauthorized person connected to an access port
- Administrator error or leaked credentials

## Trust zones

- Management
- Users
- Servers
- IoT
- Guest
- DMZ
- Attacker/test zone
- Internet simulation

Default policy between zones is deny unless a documented business flow requires access.

## Initial scenarios

| Scenario | ATT&CK | Expected detection | Preventive control | Evidence |
|---|---|---|---|---|
| Port and service scan | T1046 | Suricata alert and firewall log | Segmentation and firewall rules | Alert, PCAP, blocked/allowed flow |
| SSH password guessing | T1110 | Repeated authentication failures | Management ACL, rate limiting, key-based access | Auth log and alert |
| Web attack against Juice Shop | T1190 | IDS signature and application log | DMZ isolation and tuned rules | Request, alert and response |
| Lateral movement from IoT | T1021 | Denied inter-zone attempts | Default-deny policy | Firewall log and connectivity test |
| Rogue DHCP | Lab L2 scenario | Client receives incorrect settings before hardening | DHCP Snooping | Before/after client state |
| STP root takeover | Lab L2 scenario | Topology/root change | BPDU Guard and root controls | STP output before/after |
| MAC flooding | Lab L2 scenario | Port/MAC anomalies | Port Security | Switch counters and violation |

## Risk assessment template

For every scenario record: asset, actor, entry point, precondition, likelihood, impact, existing control, residual risk and acceptance decision.
