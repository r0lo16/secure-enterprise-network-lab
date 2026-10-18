# Architecture and Addressing

Approved design and addressing, followed by a dated record of the implementation and its remaining gaps.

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

## Approved inter-zone traffic policy — Lab A

Default policy between routed trust zones is **deny** unless a documented business flow explicitly requires access.

| Source | Destination | Service | Policy |
|---|---|---|---|
| Management | Network devices | SSH | Allow |
| Management | Servers | Administrative services | Allow |
| Users-HQ | Internal DNS | TCP/UDP 53 | Allow |
| Users-HQ | `portal.corp.lab` | TCP 443 | Allow |
| Users-HQ | Internet Simulation | HTTP/HTTPS and required DNS | Allow |
| Users-HQ | Management | Any | Deny |
| Users-HQ | Other server services | Any | Deny by default |
| Users-BR | Internal DNS | TCP/UDP 53 | Allow |
| Users-BR | `portal.corp.lab` in HQ | TCP 443 | Allow |
| Users-BR | Internet Simulation | HTTP/HTTPS and required DNS | Allow |
| Users-BR | Management | Any | Deny |
| Users-BR | Other server services | Any | Deny by default |
| IoT | Management | Any | Deny |
| IoT | Users | Any | Deny |
| IoT | Internet Simulation | Required outbound traffic | Allow |
| Guest | Internet Simulation | HTTP/HTTPS and required DNS | Allow |
| Guest | Internal zones | Any | Deny |
| Servers | Users | New unsolicited connections | Deny by default |
| VLAN 999 / Blackhole | Any routed destination | Any | Deny / no routed access |

Stateful return traffic for approved sessions is expected where the enforcing platform supports stateful inspection. In Packet Tracer, ACL behavior will be implemented and documented according to the capabilities of the selected Cisco devices.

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


## Implemented addressing and controls — 2026-10-18

This section records the implementation, not a silent amendment of the approved traffic matrix above.

| Device/segment | Address | Actual attachment or purpose |
|---|---|---|
| HQ CORE SVIs, VLANs 10/20/30/40/50 | VIP .1, CORE-01 .2, CORE-02 .3 in each 10.10.VLAN.0/24 | HSRP v1, normal priorities 110/100, preempt |
| HQ-PC-ADMIN | 10.10.10.10/24 | ACC-01 Fa0/4, VLAN10, static |
| HQ-SW-ACC-01 / ACC-02 | 10.10.10.11 / 10.10.10.12 | VLAN10 SVI; default gateway 10.10.10.1 |
| HQ-PC-USERS | DHCP in 10.10.20.0/24 | ACC-01 Fa0/5; latest supplied test .22 |
| Server-PT PVE.HYDRA.01 | 10.10.30.10/24 | ACC-01 Fa0/2; DNS, HTTPS, NTP and Syslog; not the real Proxmox host |
| Guest | DHCP in 10.10.50.0/24 | ACC-01 Fa0/3; latest supplied test .22 |
| HQ–Branch WAN | 10.255.0.0/30 | HQ Gi0/1 .1; BR Gi0/0 .2 |
| CORE-01–HQ router | 10.255.0.4/30 | CORE-01 Gi0/1 .5; HQ Gi0/0 .6 |
| CORE transit VLAN901 | 10.255.0.8/30 | CORE-01 .9; CORE-02 .10; allowed on core Po1 only |
| Branch LAN VLAN60 | 10.20.60.0/24 | BR Gi0/1 .1; switch SVI .2; latest PC DHCP .22 |
| Branch cabling | Access VLAN60 | Switch Fa0/1 to router, Fa0/2 to PC; not router-on-a-stick |
| ISP link | 203.0.113.0/30 | HQ Gi0/2 .1; ISP Gi0/0 .2 |
| Simulated Internet | 198.51.100.10/32 | ISP loopback, ICMP target only |

DHCP is centralized on HQ-RTR-EDGE-01: HQ-USERS, HQ-GUEST and BR-USERS, with .1–.20 excluded in each pool and DNS 10.10.30.10. Both CORE SVI20/50 relay to 10.255.0.6; Branch Gi0/1 relays to 10.255.0.1. These are two interfaces of the same DHCP server router, not redundant DHCP servers.

OSPF process 1 / area 0 uses router IDs 1.1.1.1, 2.2.2.2, 3.3.3.3 and 4.4.4.4, passive by default with routed adjacencies enabled. HQ originates a default route and PATs the six lab source subnets via 203.0.113.1.

SSH-MGMT on all business VTY lines permits only host 10.10.10.10. Source restriction is independent of SSH authentication. The access switches cover VTY 0–15; CORE/router source configurations expose VTY 0–4.

Package 17 attaches LABA-MGMT-IN, LABA-USERS-IN, LABA-SERVERS-IN, LABA-IOT-IN and LABA-GUEST-IN inbound on the corresponding SVI on both CORE switches, and LABA-BRANCH-IN on Branch Gi0/1. It preserves HSRP v1 UDP1985 to 224.0.0.2 and does not filter OSPF transit interfaces. Old GUEST-IN is retained as a rollback definition.

Important implementation exceptions: Guest uses internal DNS TCP/UDP53; Branch switch management remains in user VLAN60; stateless TCP established is not connection tracking; same-VLAN traffic bypasses routed ACLs. IoT Internet traffic allowed in the approved matrix has not been implemented by the stricter proposed IoT ACL and needs an explicit decision/test. Voice remains excluded from base scope as stated above.

[Current report](05-lab-a-hardening-status.md) distinguishes source-file inspection, supplied CLI, screenshots and operator reports. [Configuration deltas](../configs/packet-tracer/hardening-15-18/README.md) are not full post-stage-18 device snapshots.
