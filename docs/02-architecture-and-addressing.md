# Architecture and Addressing

This document will be completed during Phase 0 before any device configuration begins.

## Logical architecture

### Lab A — Packet Tracer

- Headquarters with redundant distribution devices
- Access layer for users, servers, management, IoT and guests
- Branch office connected through routed WAN
- Central services for DHCP, DNS, AAA, Syslog and NTP
- Internal HTTPS portal in HQ, reachable by users as `https://portal.corp.lab`
- Internet simulation for NAT and ACL validation
- HQ represents approximately 80–120 employees
- Branch represents approximately 20–30 employees
- Only a small number of Packet Tracer endpoints are required to represent each logical user/device group

### Lab B — Proxmox

- OPNsense separates LAN, DMZ and attacker/test zones
- OWASP Juice Shop resides only in the DMZ
- Kali resides in the isolated attacker/test zone
- Suricata runs on OPNsense
- Grafana, Loki and Alloy collect and present security evidence
- Proxmox host has one physical Ethernet interface (`eno1`)
- Proxmox management currently uses `vmbr0` with `192.168.20.10/24`, gateway `192.168.20.1`
- Lab B must be designed as a single-NIC architecture using logical isolation through virtual bridges/VLANs/firewall policy as appropriate

## Relationship between Lab A and Lab B

Lab A and Lab B are two separate technical environments within one project.

- Packet Tracer is used to design and validate Cisco L2/L3 architecture and controls.
- Proxmox is used for real firewall, IDS/IPS, logging and controlled offensive-security tests.
- There is no planned routed connection, tunnel, bridge or traffic exchange between Packet Tracer and Proxmox.
- Proxmox is not part of the Packet Tracer topology, and Packet Tracer does not route traffic to the Proxmox environment.
- The labs are aligned logically and through documentation: common trust-zone concepts, least privilege/default-deny principles, similar access policies and the same baseline -> attack -> detect -> harden -> retest -> evidence methodology.
- Evidence from each environment is stored in the same project repository but is clearly identified as Lab A or Lab B evidence.

This separation is an intentional architecture decision, not a missing integration to be added later.

## Initial traffic requirements

The following requirements are approved as the current Phase 0 baseline and will be expanded into a full inter-zone matrix later.

| Source | Destination | Service | Policy |
|---|---|---|---|
| HQ Users | Internal DNS | TCP/UDP 53 | Allow |
| HQ Users | Internal Portal | TCP 443 | Allow |
| HQ Users | Management | Any | Deny |
| HQ Users | Other server services | Any | Deny by default |
| Branch Users | Internal DNS | TCP/UDP 53 | Allow |
| Branch Users | Internal Portal in HQ | TCP 443 | Allow |
| Branch Users | Management | Any | Deny |
| Branch Users | Other server services | Any | Deny by default |
| Guest | Internal zones | Any | Deny |
| Guest | Internet | Required outbound services | Allow |
| IoT | Management | Any | Deny |
| IoT | Users | Any | Deny by default |

Default policy between trust zones remains deny unless a documented business flow requires access.

## Approved VLAN plan — Lab A

| VLAN | Name | Site / purpose | Trust zone |
|---:|---|---|---|
| 10 | MANAGEMENT | Network and administrative management | Management |
| 20 | USERS-HQ | Headquarters user endpoints | Users |
| 30 | SERVERS | Internal HQ services and `portal.corp.lab` | Servers |
| 40 | IOT | Low-trust IoT endpoints | IoT |
| 50 | GUEST | Guest endpoints with Internet-only access | Guest |
| 60 | USERS-BR | Branch user endpoints | Users |
| 999 | BLACKHOLE | Unused access ports / parking VLAN | None |

Voice VLAN is intentionally excluded from the base scope because IP telephony is not being implemented or tested in this project.

## Approved IP addressing plan — Lab A

| Site | VLAN | Name | Subnet | Gateway | DHCP / assignment | Allowed destinations |
|---|---:|---|---|---|---|---|
| HQ | 10 | Management | `10.10.10.0/24` | `10.10.10.1` | Static | Administrative destinations only |
| HQ | 20 | Users-HQ | `10.10.20.0/24` | `10.10.20.1` | DHCP | DNS, internal HTTPS portal, Internet |
| HQ | 30 | Servers | `10.10.30.0/24` | `10.10.30.1` | Static | Explicit only |
| HQ | 40 | IoT | `10.10.40.0/24` | `10.10.40.1` | DHCP/static as needed | Explicit only |
| HQ | 50 | Guest | `10.10.50.0/24` | `10.10.50.1` | DHCP | Internet only |
| Branch | 60 | Users-BR | `10.20.60.0/24` | `10.20.60.1` | DHCP | DNS, HQ internal HTTPS portal, Internet |
| HQ/Branch | 999 | Blackhole | No routed user subnet required | None | None | None |
| Proxmox | N/A | DMZ | TBD | TBD | Static | Explicit only |
| Proxmox | N/A | Attacker | TBD | TBD | Static | Lab targets only |

HQ follows the `10.10.x.0/24` convention while the Branch uses `10.20.x.0/24`. This makes the site easy to identify from the IP address and keeps the design simple for later OSPF and ACL work.

## Naming convention

Device names follow the pattern `<SITE>-<TYPE>-<ROLE>-<NUMBER>` where applicable.

### Packet Tracer / Lab A

- `HQ-SW-CORE-01` — first HQ core/distribution switch
- `HQ-SW-CORE-02` — second HQ core/distribution switch
- `HQ-SW-ACC-01` — first HQ access switch
- `HQ-SW-ACC-02` — second HQ access switch
- `HQ-RTR-EDGE-01` — HQ edge/WAN router
- `BR-SW-ACC-01` — Branch access switch
- `BR-RTR-EDGE-01` — Branch edge/WAN router
- `HQ-SRV-01` — internal HQ server when a generic server name is needed
- `HQ-WEB-01` — internal business web portal (`portal.corp.lab`)
- `HQ-DNS-01` — internal DNS service if deployed separately
- `HQ-ADMIN-01` — administrator workstation
- `HQ-USER-01` — representative HQ user workstation
- `BR-USER-01` — representative Branch user workstation
- `HQ-IOT-01` — representative HQ IoT device
- `HQ-GUEST-01` — representative guest client

### Proxmox / Lab B

- `PVE-FW-01` — OPNsense firewall
- `DMZ-WEB-01` — OWASP Juice Shop target
- `ATTACK-KALI-01` — Kali Linux attacker/test VM
- `SEC-LOG-01` — Loki/Grafana/Alloy logging and observability services

### Interface naming and descriptions

Physical Cisco interface names remain the platform defaults, for example `Gi0/1`, `Gi0/2`, `Fa0/1`, etc. Important links must use interface descriptions such as:

- `UPLINK-TO-HQ-SW-CORE-02`
- `TRUNK-TO-HQ-SW-ACC-01`
- `USER-HQ-01`
- `WAN-TO-BR-RTR-EDGE-01`

The term `SD-WAN` is intentionally not used in device names because SD-WAN is not part of the current project scope.

## Required diagrams

- Physical/logical Packet Tracer topology
- VLAN and routing diagram
- Proxmox virtual network and trust-zone diagram
- Log and alert data flow
