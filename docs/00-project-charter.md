# Project Charter and Requirements

## Objective

Design, build and validate a small enterprise network, then demonstrate through repeatable evidence that selected attacks can be detected and mitigated.

## Business scenario

The simulated organization has a headquarters, one branch office and services exposed in a DMZ. Users, administrators, servers, IoT devices and guests require separate trust zones and explicitly defined communication paths.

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

### Proxmox

OPNsense, Suricata, Kali Linux, OWASP Juice Shop, Loki, Grafana and Grafana Alloy.

## Constraints

- Host: Intel i5-6500T, 12 GB RAM, 128 GB SSD
- Prefer LXC and thin provisioning where appropriate
- Kali is powered on only during controlled tests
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
