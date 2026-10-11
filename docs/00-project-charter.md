# Project Charter and Requirements

## Objective

Design, build and validate a small enterprise network, then demonstrate through repeatable evidence that selected attacks can be detected and mitigated.

## Business scenario

The simulated organization is a medium-sized company with one headquarters (HQ), one branch office and services exposed in a DMZ. Users, administrators, servers, IoT devices and guests require separate trust zones and explicitly defined communication paths.

### Organization scale

- HQ: approximately 80–120 employees
- Branch: approximately 20–30 employees
- Packet Tracer endpoints represent groups of real users; the lab does not need one simulated endpoint per employee
- HQ contains administrators, office users, internal servers, IoT devices and guest access
- Branch contains users and a small number of IoT devices, with no substantial local server infrastructure

## Functional requirements

### HQ users

HQ users require:

- DNS resolution for internal services
- HTTPS access to the internal portal at `https://portal.corp.lab`
- Internet access

HQ users must not have:

- Administrative access to network infrastructure
- Access to the Management trust zone
- General unrestricted access to internal servers

Initial intended internal flows:

- HQ Users -> DNS Server: TCP/UDP 53 — allow
- HQ Users -> Internal Web Server: TCP 443 — allow
- HQ Users -> Management: deny
- HQ Users -> Other internal server services: deny unless explicitly documented later

### Branch users

Branch users require:

- DNS resolution
- HTTPS access to the internal portal hosted in HQ at `https://portal.corp.lab`
- Internet access

Branch users must not have:

- Administrative access to network infrastructure
- Access to the Management trust zone
- Unrestricted access to internal server services

### Security policy baseline

- Inter-zone policy is default deny unless a documented business flow requires access
- Administrative access is restricted to the Management zone
- Guest access is Internet-only
- IoT is treated as a low-trust zone and must not freely initiate traffic toward Users or Management
- DMZ access to internal networks is explicitly controlled
- Network device administration uses SSH and centralized AAA where supported
- Syslog and NTP are centralized

## Learning objectives

- Enterprise L2/L3 design and troubleshooting
- Segmentation, least privilege and network hardening
- Firewall and IDS/IPS operation
- Attack simulation in an isolated environment
- Detection engineering and log analysis
- Repeatable testing, evidence collection and technical reporting
- Configuration generation and audit automation

## Base scope

### Packet Tracer

VLANs, trunks, RSTP, EtherChannel, HSRP, OSPF, ACLs, NAT, Port Security, DHCP Snooping, BPDU Guard, SSH, AAA, Syslog and NTP.

Current lab software baseline:

- Cisco Packet Tracer 9.0.1
- Primary Packet Tracer workstation: HP x64

### Proxmox

OPNsense, Suricata, Kali Linux, OWASP Juice Shop, Loki, Grafana and Grafana Alloy.

Current host baseline:

- Proxmox VE 8.4.14
- Kernel 6.8.12-16-pve
- Intel i5-6500T
- Approximately 12 GB RAM
- 128 GB SSD
- One physical Ethernet interface (`eno1`)
- Management bridge: `vmbr0`
- Management address: `192.168.20.10/24`
- Default gateway: `192.168.20.1`
- Lab B must therefore support a single-NIC Proxmox design with logical isolation using bridges/VLANs/firewalling where appropriate

Available installation media at inventory time:

- Kali Linux 2026.1 amd64 ISO
- Debian 12 LXC template
- CentOS Stream 9 LXC template
- Ubuntu 24.10 LXC template (not preferred for new project services because it is no longer a suitable current baseline)

## Constraints

- Host: Intel i5-6500T, 12 GB RAM, 128 GB SSD
- Only one physical Ethernet port is available on the Proxmox host
- Prefer LXC and thin provisioning where appropriate
- Kali is powered on only during controlled tests
- Existing workloads already consume part of host memory and storage
- The configured SMB backup storage was approximately 99.7% full during Phase 0 inventory and is treated as an existing operational constraint
- Wazuh is not part of the base scope
- Site-to-site VPN is optional
- No attack traffic may leave the isolated lab
- No secrets, real credentials or sensitive logs may be committed

## Definition of done

- Architecture and addressing are documented.
- Threats are mapped to preventive and detective controls.
- Each selected scenario has reproducible before/after evidence.
- Custom Suricata rules and Grafana views are documented.
- Configuration checks run without embedded secrets.
- Final report explains findings, limitations and lessons learned.
