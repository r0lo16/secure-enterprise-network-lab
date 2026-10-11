# Threat Model

## Protected assets

- A01 — Network infrastructure: routers, switches and OPNsense
- A02 — Administrative access: SSH, AAA and administrator identities
- A03 — Network configuration: VLANs, ACLs, OSPF, HSRP and firewall rules
- A04 — Core network services: DNS, DHCP, NTP, AAA and Syslog
- A05 — Internal business portal: `portal.corp.lab`
- A06 — Internal user networks: HQ Users and Branch Users
- A07 — Server network: internal HQ servers
- A08 — Security monitoring: Suricata, Loki, Grafana and Grafana Alloy
- A09 — DMZ services: OWASP Juice Shop and associated test data
- A10 — Proxmox infrastructure: host, bridges, VMs and LXCs
- A11 — Security evidence: logs, PCAPs, screenshots and test results
- A12 — Configuration repository and project documentation

`portal.corp.lab` is a normal protected business service hosted in the HQ server environment. OWASP Juice Shop is a separate intentionally vulnerable test target hosted in the DMZ.

## Threat actors

- T01 — External attacker targeting services exposed in the DMZ
- T02 — Compromised internal workstation operating from a legitimate user network
- T03 — Malicious or compromised IoT or Guest device attempting unauthorized inter-zone access
- T04 — Unauthorized person or device connected to an access port
- T05 — Administrator error or leaked administrative credentials

A separate malicious-insider actor is intentionally excluded from the current base scope to keep the project focused and reproducible.

## Trust zones

- Z01 — Management: administration of network devices, firewalls and servers
- Z02 — Users: normal business users; HQ Users and Branch Users are separate VLANs/subnets but share the same logical trust level
- Z03 — Servers: DNS, DHCP, AAA, Syslog, NTP, `portal.corp.lab` and other explicitly approved internal services
- Z04 — IoT: low-trust devices with tightly restricted access to other internal zones
- Z05 — Guest: untrusted guest access with Internet-only policy
- Z06 — DMZ: exposed test services, including OWASP Juice Shop
- Z07 — Attacker/Test: Kali Linux and other controlled sources of lab test traffic
- Z08 — Internet Simulation: simulated external network used for NAT, routing and access-control validation

Default policy between zones is deny unless a documented business flow requires access.

Initial examples:

- Users -> Servers: allow only explicitly required services such as DNS and HTTPS to `portal.corp.lab`
- Users -> Management: deny
- IoT -> Users: deny
- IoT -> Management: deny
- Guest -> Internal zones: deny
- Guest -> Internet Simulation: allow
- Attacker/Test -> DMZ: allow only for a defined controlled test
- DMZ -> Internal zones: deny by default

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
