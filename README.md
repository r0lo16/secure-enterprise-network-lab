# Secure Enterprise Network Lab — Attack, Detect, Defend

A security-focused portfolio project designed to demonstrate the complete lifecycle:

**design → baseline → attack → detect → harden → retest → evidence**

The project combines a Cisco Packet Tracer enterprise-network baseline with a separate, operational isolated Proxmox security lab.

## Current status — 2026-12-10

The [final project report](docs/16-final-project-report.md) summarizes the architecture, verified results, backup and remaining acceptance checks.

- **Lab A CI:** the port audit passed for five switches on main. [GitHub Actions result](https://github.com/r0lo16/secure-enterprise-network-lab/actions/runs/48557466440)
- **Lab B:** LABB-09 passed all five segmentation checks. LABB-10 confirmed the HTTP test marker in local Suricata EVE. [Test evidence](docs/15-lab-b-segmentation-and-http-marker-2026-12-09.md)
- **Backup:** VM 210 and CTs 211–215 were copied off-host. All six archives passed the compression integrity test. A restore rehearsal remains open.

## Earlier milestones

**Mini SOC — 2026-12-06:** CT215 (Debian 12 unprivileged LXC) runs Loki 3.7.11, Alloy 1.22.0 and Grafana 13.3.2. PF and three historical Suricata SIDs are centralized; LABB-07 fresh DNS log forwarding PASS. Grafana health HTTP200, database OK, loopback-only listener and Explore PF results verified. Three systemd hardening directives were independently identified as incompatible with the LXC mount namespace and overridden locally; AppArmor and unprivileged isolation retained. Dashboard provisioning, fresh IDS retest, LABB-08, expanded-stack persistence, backup and attack/defense acceptance remain open. [Full Mini SOC runbook](docs/13-lab-b-mini-soc-pf-suricata-2026-12-06.md).

**Lab B expansion — 2026-12-05:** CT213 dnsmasq 2.90 (offline installation), CT214 Juice Shop 20.5.0 / Node v24.23.0 in dedicated DMZ, narrow stateful PF rules, internal DNS and loopback SSH browser access are operational. Three custom Suricata signatures SID 9000210 (HTTP URI), 9000211 (DNS UDP/TCP), 9000212 (HTTP User-Agent on TCP3000) produced fresh EVE alerts with action allowed. Before/after PF evidence, ten DMZ acceptance checks and HTTP200 after CT211 resolver reboot were observed. These are benign marker detections, not exploit/IPS acceptance. Custom rules moved outside generated rules directory; manual YAML override and upgrade persistence remain open. At that milestone SOC was pending; see Dec6 update above. Kali attack scenarios, automation and full project acceptance remain pending. [Full implementation/runbook, business rationale, commands, evidence and limitations](docs/12-lab-b-dns-dmz-web-detection-2026-12-05.md).

### Historical baseline and acceptance milestones

**Configuration work on the current Lab A baseline is closed and privately archived with explicit limitations. This is NOT full acceptance of every original security requirement or completion of the whole project.**

Final artifact: `LabA_23_final_baseline.pkt`, Packet Tracer9.0.1.0858,112414bytes. SHA-256: `9744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d`.

- Private offline inspection confirms **8/8 IOS running/startup configurations match**, all eight equal the working19 configuration, and all15 logical links are retained. Normal HSRP priorities110/100 and routed ACL attachments are preserved.
- The AAA pilot **failed its required privilege15 result**: two fresh SSH outputs showed level1. It was rolled back. The final file has no active AAA, retains login local / SSH-only / SSH-MGMT, and restores the original HQ console state. The exact reason EXEC authorization was not bound is not proven.
- Earlier supplied CLI/image observations support Port Security foreign-MAC violations0→2, BPDU Guard err-disabled/log receipt/cleanup, restored HSRP roles, OSPF FULL, LACP, CORE NTP, DHCP entries and fresh HQ Users PAT. Application acceptance and stage22 reopening were collectively reported by the operator.
- Rogue DHCP remains **deferred / not accepted**. Full STP root takeover and MAC flooding were not replaced by the narrower guard/MAC-admission checks.
- Fresh post-rollback SSH privilege15 output and independent reopening observation of the LAST stage23 file are still absent. Offline save consistency is not a simulator reload/runtime test.

Start with the [Lab A closure report](docs/07-lab-a-baseline-closure-2026-11-15.md), [current evidence and artifact metadata](evidence/lab-a-2026-11-15/README.md), [test matrix](docs/03-test-plan.md), and [implementation journal](docs/04-implementation-journal.md). The [AAA procedure](configs/packet-tracer/aaa-pilot/README.md) is retained as a failed historical pilot, not the next task.

**Lab B acceptance update (2026-11-22):** The OPNsense guest is running with CLIENT and SERVER interfaces configured and both test LXC containers running. A Python HTTP server in CT 212 is managed via systemd. **LABB-01 PASS:** CT 211 received HTTP/1.0 200 OK from CT 212, and the firewall live log identified LABB_ALLOW_HTTP/pass. **LABB-02 PASS:** a TCP 22 connection timed out, while the live firewall log confirmed LABB_DENY_CLIENT_SSH/block. The initial HTTP failure was caused by both a nonpersistent background web server and missing/unapplied CLIENT PF pass rules; these were corrected. **LABB-03 PASS (2026-11-22):** Suricata PCAP IDS on CLIENT/vtnet1 detected a controlled HTTP `/ids-test` request with custom SID **9000210**; the GUI recorded action `allowed` (detection, **not IPS blocking**). See the [completed three-test Lab B report, commands and troubleshooting](docs/10-lab-b-ids-allow-block-detect-2026-11-22.md) and [earlier firewall ACL snapshot](docs/09-lab-b-firewall-acl-evidence-2026-11-22.md). Manual Suricata rule-file overrides, post-reboot persistence and an unscoped duplicate HTTP pass rule remain to review.

**Lab B retest (2026-12-03):** **3/3 operational tests PASS** based on fresh operator-supplied evidence: HTTP 200 on Client → WWW; TCP/22 timeout correlated with OPNsense raw filterlog `block,in` on `vtnet1` at 18:54:50–52 UTC and 18:59:37–39 UTC; Suricata SID **9000210**, action `allowed`, new IDS screenshot. Live View appeared empty but `/var/log/filter/filter_20261203.log` contained the blocked packets. Suricata is running, its custom rule and YAML include remain present, and `suricata -T` returned 0. **No controlled VM reboot/cold boot was evidenced**; manual rule-file overrides remain an open risk. [Full dated retest and commands](docs/10-lab-b-ids-allow-block-detect-2026-11-22.md).

**Lab B cold-boot acceptance (2026-12-03): 3/3 PASS.** VM210 OPNsense was gracefully powered off and restarted from disk. Post-start CT211→CT212 HTTP returned 200; PF raw log confirmed TCP/22 `block,in` at 20:11:17–19 UTC; a new Suricata SID **9000210** alert appeared after an `/ids-test` request (action `allowed`, CLIENT; **IDS not IPS**). Suricata service, custom signature, config includes and PF persisted. Snapshot `labb_pre_reboot_20261203` created. Proxmox `pve/data` LVM-thin enlarged by +10 GiB and metadata by +256 MiB: pool 53.93→63.93 GiB, used 67.73%→57.13%, VG free 4.25 GiB. **Outstanding:** manual YAML overrides, thin-pool alerting/backup, unrelated extended scenarios. [Full commands, tests and limitations](docs/11-lab-b-cold-boot-persistence-lvm-resize-2026-12-03.md).

**Lab B cold-boot verification and next-day retest (2026-12-03–04):** VM210 was gracefully powered off and started again on **03 Dec** (guest boot time `2026-12-03 20:06:10`); the controlled cold-boot checks recorded **3/3 PASS**, including firewall PF `block,in` and an IDS alert after restart. A separate **04 Dec 08:21** functional check showed management HTTPS **200**, CT211→CT212 HTTP **200**, SSH **timeout**, and a **fresh SID 9000210** alert (CLIENT, `10.77.10.10:33990 → 10.77.20.10:80`, `allowed`). **04 Dec SSH timeout does not by itself prove a fresh 04 Dec PF block log**; most recent supplied PF blocks were dated 03 Dec after boot. Suricata was running (PID 77416), validated with exit code 0, but **manual `rule-files` overwrites** remain. VM210 snapshot `labb_pre_reboot_20261203` exists; LVM-thin was extended from ~53.93 to ~63.93 GiB while preserving VM210, leaving ~4.25 GiB free in VG. Snapshot is not an independent backup; no upgrade/managed-rule-feed persistence proven. See [cold-boot and storage report](docs/11-lab-b-cold-boot-persistence-lvm-resize-2026-12-03.md).

**Historical Lab B bootstrap (2026-11-16):** Proxmox resources audited, OPNsense VM 210 created (12 GiB disk, 4 GiB RAM, 3 virtual NICs), and test LXC 211/212 exist (both last observed stopped). Initial VM start failed because Intel VT-x was disabled in BIOS; the host was rebooted with VT-x enabled and `vmx`, `/dev/kvm`, `kvm_intel` were then confirmed. The `qm start 210` command was issued without a displayed error, but guest installation, firewall policies, Suricata and demo tests are **not confirmed**. See [Lab B Proxmox bootstrap and VT-x troubleshooting (2026-11-16)](docs/08-lab-b-proxmox-bootstrap-2026-11-16.md). Lab A and Lab B remain separate; CI/automation and security acceptance are unfinished.

Open requirement/evidence gaps include portal.corp.lab (tested alias:portal.lab.test), IoT policy/host validation, Branch management sharing VLAN60, failure coverage, per-device NTP evidence/real-world time, and other residual risks listed in the closure report. Original requirements are retained, not silently waived. Raw final PKT, credential-bearing JSON/XML and the private archive are **not published**.

## Labs

### Lab A — Cisco Packet Tracer

HQ and branch baseline covering VLANs, RSTP, EtherChannel, HSRP, OSPF, ACLs, NAT, Port Security, DHCP Snooping, BPDU Guard, SSH, Syslog and NTP. The local AAA pilot failed and was reverted; the baseline retains local SSH authentication.

### Lab B — Proxmox

OPNsense VM 210 and isolated test LXC 211/212 are running; ACL demo **HTTP PASS + logged SSH BLOCK** was observed on 2026-11-22. Suricata PCAP IDS alert SID 9000210 is confirmed (`allowed`, not an IPS drop). The DNS and Juice Shop DMZ expansion is operational as of 2026-12-05 (see report 12). Loki, Grafana and Alloy are operational as of Dec6 (report 13); Kali attack scenarios and dashboard acceptance remain pending. See [bootstrap and VT-x troubleshooting](docs/08-lab-b-proxmox-bootstrap-2026-11-16.md) [ACL implementation and evidence](docs/09-lab-b-firewall-acl-evidence-2026-11-22.md), and [IDS/DETECT acceptance](docs/10-lab-b-ids-allow-block-detect-2026-11-22.md).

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

- [Lab B Mini SOC — centralized logging and Grafana (2026-12-05–06)](docs/13-lab-b-mini-soc-pf-suricata-2026-12-06.md)

- [Lab B DNS, DMZ, Juice Shop and Web Detection — full runbook (2026-12-05)](docs/12-lab-b-dns-dmz-web-detection-2026-12-05.md)
- [Lab B cold boot and storage (2026-12-03–04)](docs/11-lab-b-cold-boot-persistence-lvm-resize-2026-12-03.md)

- [Project charter](docs/00-project-charter.md)
- [Threat model](docs/01-threat-model.md)
- [Architecture and addressing](docs/02-architecture-and-addressing.md)
- [Test plan and evidence matrix](docs/03-test-plan.md)
- [Implementation journal](docs/04-implementation-journal.md)
- [Lab B MVP — ALLOW / BLOCK / DETECT, CLI and troubleshooting (2026-11-22)](docs/10-lab-b-ids-allow-block-detect-2026-11-22.md)
- [Lab B firewall ACL results, commands and troubleshooting (2026-11-22)](docs/09-lab-b-firewall-acl-evidence-2026-11-22.md)
- [Lab B Proxmox bootstrap and VT-x troubleshooting (2026-11-16)](docs/08-lab-b-proxmox-bootstrap-2026-11-16.md)
- [Current Lab A closure, final artifact and open scope](docs/07-lab-a-baseline-closure-2026-11-15.md)
- [Historical recovery / pre-pilot status, 2026-11-14](docs/06-lab-a-progress-2026-11-14.md)
- [Historical Lab A hardening status, stages 14–18](docs/05-lab-a-hardening-status.md)
- [Security and safety rules](SECURITY.md)

## Scope decisions

- Loki, Grafana and Grafana Alloy are the base observability stack.
- Wazuh is outside the base scope due to hardware constraints.
- Site-to-site VPN is optional.
- The repository remains private during development and may be published only after secret and evidence sanitization.


