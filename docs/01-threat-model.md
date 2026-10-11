# Threat Model

## Protected assets

| ID | Asset | Description |
|---|---|---|
| A01 | Network infrastructure | Routers, switches and OPNsense used to provide connectivity and enforce segmentation. |
| A02 | Administrative access | SSH, AAA and administrator accounts used to manage infrastructure. |
| A03 | Network configuration | VLANs, ACLs, routing, HSRP, firewall policy and other security-relevant configuration. |
| A04 | Core network services | DNS, DHCP, NTP, AAA and Syslog services required by the environment. |
| A05 | Internal business portal | Legitimate HQ-hosted HTTPS service available as `https://portal.corp.lab`; this is not the intentionally vulnerable Juice Shop target. |
| A06 | Internal user networks | HQ Users and Branch Users networks and their endpoint connectivity. |
| A07 | Server network | Internal HQ server systems and services. |
| A08 | Security monitoring | Suricata, Loki, Grafana and Grafana Alloy used for detection and evidence collection. |
| A09 | DMZ services | Services deliberately placed in the DMZ, including OWASP Juice Shop as an intentionally vulnerable test target. |
| A10 | Proxmox infrastructure | Proxmox host, virtual bridges, VMs and LXC containers supporting Lab B. |
| A11 | Security evidence | Sanitized logs, PCAPs, screenshots, test commands and before/after results used to support security claims. |
| A12 | Configuration repository | GitHub repository and project documentation containing configuration, design decisions and implementation history. |

The internal business portal and OWASP Juice Shop serve different purposes:

- `portal.corp.lab` is a legitimate business application in the HQ server environment and should be protected according to least-privilege rules.
- OWASP Juice Shop is an intentionally vulnerable application in the DMZ and is used only as an authorized security-testing target.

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
