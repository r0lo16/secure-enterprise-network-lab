# Architecture and Addressing

This document will be completed during Phase 0 before any device configuration begins.

## Logical architecture

### Lab A — Packet Tracer

- Headquarters with redundant distribution devices
- Access layer for users, servers, management, IoT and guests
- Branch office connected through routed WAN
- Central services for DHCP, AAA, Syslog and NTP
- Internet simulation for NAT and ACL validation

### Lab B — Proxmox

- OPNsense separates LAN, DMZ and attacker/test zones
- OWASP Juice Shop resides only in the DMZ
- Kali resides in the isolated attacker/test zone
- Suricata runs on OPNsense
- Grafana, Loki and Alloy collect and present security evidence

## Addressing worksheet

| Site | VLAN | Name | Subnet | Gateway | DHCP range | Allowed destinations |
|---|---:|---|---|---|---|---|
| HQ | TBD | Management | TBD | TBD | Static | TBD |
| HQ | TBD | Users | TBD | TBD | TBD | TBD |
| HQ | TBD | Servers | TBD | TBD | Static | TBD |
| HQ | TBD | IoT | TBD | TBD | TBD | TBD |
| HQ | TBD | Guest | TBD | TBD | TBD | Internet only |
| Branch | TBD | Users | TBD | TBD | TBD | TBD |
| Proxmox | TBD | DMZ | TBD | TBD | Static | Explicit only |
| Proxmox | TBD | Attacker | TBD | TBD | Static | Lab targets only |

## Naming convention

Use predictable names such as:

- HQ-CORE-01, HQ-CORE-02
- HQ-SW-01
- BR-RTR-01, BR-SW-01
- PVE-FW-01
- DMZ-WEB-01
- SEC-LOG-01
- ATTACK-KALI-01

## Required diagrams

- Physical/logical Packet Tracer topology
- VLAN and routing diagram
- Proxmox virtual network and trust-zone diagram
- Log and alert data flow
