# Secure Enterprise Network Lab — Attack, Detect, Defend

A security-focused portfolio lab that demonstrates the complete lifecycle:

**design → baseline → attack → detect → harden → retest → evidence**

The project combines a Cisco Packet Tracer enterprise network with an isolated Proxmox security lab.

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
- [ ] Phase 1 — Minimal Packet Tracer topology
- [ ] Phase 2 — HQ redundancy and dynamic routing
- [ ] Phase 3 — L2/L3 attacks and hardening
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
- [Security and safety rules](SECURITY.md)

## Scope decisions

- Loki, Grafana and Grafana Alloy are the base observability stack.
- Wazuh is outside the base scope due to hardware constraints.
- Site-to-site VPN is optional.
- The repository remains private during development and may be published only after secret and evidence sanitization.
