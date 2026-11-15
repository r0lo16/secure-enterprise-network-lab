# Secure Enterprise Network Lab — Attack, Detect, Defend

A security-focused portfolio project designed to demonstrate the complete lifecycle:

**design → baseline → attack → detect → harden → retest → evidence**

The project combines a Cisco Packet Tracer enterprise-network baseline with a separately planned isolated Proxmox security lab.

## Current status — 2026-11-15

**Configuration work on the current Lab A baseline is closed and privately archived with explicit limitations. This is NOT full acceptance of every original security requirement or completion of the whole project.**

Final artifact: `LabA_23_final_baseline.pkt`, Packet Tracer9.0.1.0858,112414bytes. SHA-256: `9744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d`.

- Private offline inspection confirms **8/8 IOS running/startup configurations match**, all eight equal the working19 configuration, and all15 logical links are retained. Normal HSRP priorities110/100 and routed ACL attachments are preserved.
- The AAA pilot **failed its required privilege15 result**: two fresh SSH outputs showed level1. It was rolled back. The final file has no active AAA, retains login local / SSH-only / SSH-MGMT, and restores the original HQ console state. The exact reason EXEC authorization was not bound is not proven.
- Earlier supplied CLI/image observations support Port Security foreign-MAC violations0→2, BPDU Guard err-disabled/log receipt/cleanup, restored HSRP roles, OSPF FULL, LACP, CORE NTP, DHCP entries and fresh HQ Users PAT. Application acceptance and stage22 reopening were collectively reported by the operator.
- Rogue DHCP remains **deferred / not accepted**. Full STP root takeover and MAC flooding were not replaced by the narrower guard/MAC-admission checks.
- Fresh post-rollback SSH privilege15 output and independent reopening observation of the LAST stage23 file are still absent. Offline save consistency is not a simulator reload/runtime test.

Start with the [Lab A closure report](docs/07-lab-a-baseline-closure-2026-11-15.md), [current evidence and artifact metadata](evidence/lab-a-2026-11-15/README.md), [test matrix](docs/03-test-plan.md), and [implementation journal](docs/04-implementation-journal.md). The [AAA procedure](configs/packet-tracer/aaa-pilot/README.md) is retained as a failed historical pilot, not the next task.

**Next:** discuss the next project question and, before any Lab B deployment, refresh the Proxmox resource/isolation inventory. Lab B, CI/automation and full security acceptance remain unfinished. Lab A and Lab B are technically separate; no migration or network integration is claimed.

Open requirement/evidence gaps include portal.corp.lab (tested alias:portal.lab.test), IoT policy/host validation, Branch management sharing VLAN60, failure coverage, per-device NTP evidence/real-world time, and other residual risks listed in the closure report. Original requirements are retained, not silently waived. Raw final PKT, credential-bearing JSON/XML and the private archive are **not published**.

## Labs

### Lab A — Cisco Packet Tracer

HQ and branch baseline covering VLANs, RSTP, EtherChannel, HSRP, OSPF, ACLs, NAT, Port Security, DHCP Snooping, BPDU Guard, SSH, Syslog and NTP. The local AAA pilot failed and was reverted; the baseline retains local SSH authentication.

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
- [ ] Phase 3 — Current baseline configuration work closed; foreign-MAC/BPDU checks evidenced; AAA failed/reverted and rogue DHCP deferred; full security acceptance remains open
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
- [Current Lab A closure, final artifact and open scope](docs/07-lab-a-baseline-closure-2026-11-15.md)
- [Historical recovery / pre-pilot status, 2026-11-14](docs/06-lab-a-progress-2026-11-14.md)
- [Historical Lab A hardening status, stages 14–18](docs/05-lab-a-hardening-status.md)
- [Security and safety rules](SECURITY.md)

## Scope decisions

- Loki, Grafana and Grafana Alloy are the base observability stack.
- Wazuh is outside the base scope due to hardware constraints.
- Site-to-site VPN is optional.
- The repository remains private during development and may be published only after secret and evidence sanitization.


