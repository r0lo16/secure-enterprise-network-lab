# Secure Enterprise Network Lab — Attack, Detect, Defend

A security-focused portfolio lab that demonstrates the complete lifecycle:

**design → baseline → attack → detect → harden → retest → evidence**

The project combines a Cisco Packet Tracer enterprise network with an isolated Proxmox security lab.

## Current status — 2026-11-14

**Lab A is operational and in final acceptance; it is not yet fully signed off. The local AAA pilot is the current task, with instructions prepared but no execution results supplied.**

- Controlled foreign-MAC admission test: Port Security restrict stayed Secure-up and the violation count increased from 0 to 2; original HQ Users service was restored (CLI plus operator confirmation).
- BPDU Guard: a temporary endpoint port became err-disabled, the server received BPDU-Guard/ERR_DISABLE messages, and the port was returned to shutdown/VLAN999 (CLI and screenshot observations).
- Project recovery: checkpoint19 opens according to the operator. Offline comparison with failing checkpoint21 found identical running/startup configuration on all eight shared IOS devices, the same 15 logical links and unchanged inspected server service settings. Working from19 avoids rebuilding those configurations. The exact crash cause is **not established**.
- Final supplied CLI: CORE-01 Active110 / CORE-02 Standby100 on five VLANs; two OSPF neighbors FULL; LACP Po1(SU) with two(P) members; CORE-01 NTP synchronized to10.10.30.10.
- Fresh PAT entries translate HQ Users10.10.20.22 to203.0.113.1 for simulated Internet198.51.100.10. DHCP screenshot shows .22 leases for HQ Users, Guest and Branch.
- The operator collectively confirmed the latest DNS/Internet/HTTPS, Guest-isolation, Admin-SSH and checkpoint-reopening checklist. These are operator-reported results, not newly collected per-test logs. Temporary VLAN50 takeover is reported; the supplied HSRP CLI directly proves the restored roles, not the takeover instant.
- Rogue-DHCP blocking experiment is **deferred / not accepted**. A lone DHCP-request-failed report is not a controlled A/B/C result. Full STP root-takeover and MAC-flooding scenarios are not replaced by the separate BPDU/foreign-MAC checks.

**Next:** execute the guarded local AAA pilot on HQ-RTR-EDGE-01; collect password-rejection / fresh SSH privilege15 / access-continuity results; save, reopen and inspect the final checkpoint. No results for stage23 or independently inspected stage22/23 file are claimed.

Read the [current progress report](docs/06-lab-a-progress-2026-11-14.md), [test matrix](docs/03-test-plan.md), [new evidence notes](evidence/lab-a-2026-11-14/README.md) and [AAA pilot / rollback](configs/packet-tracer/aaa-pilot/README.md). The [stage14–18 report](docs/05-lab-a-hardening-status.md) is retained as history.

Open scope/evidence items include portal.corp.lab (tested name: portal.lab.test), IoT validation/policy reconciliation, Branch management sharing VLAN60, individual non-core NTP evidence and final failure/persistence acceptance. Lab B and automation/CI remain separate unfinished work. Lab A and Lab B remain technically isolated.

## Labs

### Lab A — Cisco Packet Tracer

HQ and branch network covering VLANs, RSTP, EtherChannel, HSRP, OSPF, ACLs, NAT, Port Security, DHCP Snooping, BPDU Guard, SSH, AAA, Syslog and NTP.

### Lab B — Proxmox

A planned isolated environment using OPNsense with Suricata, Kali Linux, OWASP Juice Shop, Loki, Grafana and Grafana Alloy. Deployment and attack/detection acceptance are not claimed by the Lab A update.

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
- [ ] Phase 2 — HQ redundancy and dynamic routing — final restored state evidenced; VLAN50 takeover reported; broader failure acceptance remains open
- [ ] Phase 3 — L2/L3 controls operational; foreign-MAC/BPDU checks evidenced; rogue DHCP deferred; full attack coverage and local AAA pilot remain open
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
- [Current Lab A progress and recovery / AAA status](docs/06-lab-a-progress-2026-11-14.md)
- [Historical Lab A hardening status, stages 14–18](docs/05-lab-a-hardening-status.md)
- [Security and safety rules](SECURITY.md)

## Scope decisions

- Loki, Grafana and Grafana Alloy are the base observability stack.
- Wazuh is outside the base scope due to hardware constraints.
- Site-to-site VPN is optional.
- The repository remains private during development and may be published only after secret and evidence sanitization.

