# Secure Enterprise Network Lab — Attack, Detect, Defend

A security-focused portfolio lab that demonstrates the complete lifecycle:

**design → baseline → attack → detect → harden → retest → evidence**

The project combines a Cisco Packet Tracer enterprise network with an isolated Proxmox security lab.

## Current status — 2026-10-18

Lab A has an operational HQ–Branch baseline with DHCP, DNS, HTTPS, routing/PAT and functional ACL tests. Hardening packages 15–18 have been applied by the operator. SSH management restrictions, unused-port shutdown, DHCP Snooping bindings and Port Security configuration have been evidenced; the controlled rogue-DHCP, foreign-MAC and BPDU-Guard attack/retest scenarios are **not yet performed**.

Syslog reception from all seven business devices is visible in the supplied screenshot. NTP synchronization is directly evidenced on both CORE switches; fleet-wide stratum 2 was reported by the operator, but individual current CLI excerpts for the other five devices have not been supplied. The lab reference time is 2026-10-16, not the update date.

The approved portal name remains `portal.corp.lab`. HTTPS was tested under `portal.lab.test`; the additional DNS name and its end-to-end test still need explicit evidence. Local AAA, IoT validation/policy reconciliation, final failure tests, automation/CI and Lab B security scenarios remain open.

See the [current report](docs/05-lab-a-hardening-status.md), [test plan](docs/03-test-plan.md), [configuration deltas](configs/packet-tracer/hardening-15-18/README.md) and [evidence notes](evidence/lab-a-2026-10-18/README.md). Lab A and Lab B remain technically separate.

## Labs

### Lab A — Cisco Packet Tracer

HQ and branch network covering VLANs, RSTP, EtherChannel, HSRP, OSPF, ACLs, NAT, Port Security, DHCP Snooping, BPDU Guard, SSH, AAA, Syslog and NTP.

### Lab B — Proxmox

An isolated environment containing OPNsense with Suricata, Kali Linux, OWASP Juice Shop, Loki, Grafana and Grafana Alloy.

## Methodology

1. Define requirements and the threat model.
2. Build a deliberately limited baseline.
3. Execute controlled attacks only inside the lab.
4. Capture logs, alerts and network evidence.
5. Apply hardening and detection rules.
6. Repeat the same tests.
7. Compare results and document conclusions.

## Project phases

- [ ] Phase 0 — Requirements, threat model, addressing and repository baseline
- [x] Phase 1 — Minimal Packet Tracer topology and basic connectivity
- [ ] Phase 2 — HQ redundancy and dynamic routing — configuration operational; failure acceptance remains open
- [ ] Phase 3 — L2/L3 attacks and hardening — controls applied; functional tests passed, attack/retests pending
- [ ] Phase 4 — Proxmox, OPNsense, DMZ and observability
- [ ] Phase 5 — Controlled attacks and detection engineering
- [ ] Phase 6 — Configuration automation and security audit
- [ ] Phase 7 — Final report and portfolio release

## Documentation

- [Project charter](docs/00-project-charter.md)
- [Threat model](docs/01-threat-model.md)
- [Architecture and addressing](docs/02-architecture-and-addressing.md)
- [Test plan and evidence matrix](docs/03-test-plan.md)
- [Implementation journal](docs/04-implementation-journal.md)
- [Lab A hardening status, stages 14–18](docs/05-lab-a-hardening-status.md)
- [Security and safety rules](SECURITY.md)

## Scope decisions

- Loki, Grafana and Grafana Alloy are the base observability stack.
- Wazuh is outside the base scope due to hardware constraints.
- Site-to-site VPN is optional.
- The repository remains private during development and may be published only after secret and evidence sanitization.
