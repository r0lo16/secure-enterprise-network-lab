# Lab A — current baseline closure and residual work

Updated **2026-11-15 (Europe/Warsaw)**. **Configuration work on the current Packet Tracer baseline is closed and privately archived with documented limitations.** This is not full acceptance of every original security requirement, not a successful AAA rollout, and not completion of the entire project.

## Current artifact and static verification

| Item | Inspected result |
|---|---|
| Final filename | LabA_23_final_baseline.pkt |
| Packet Tracer version | 9.0.1.0858 |
| File size | 112414bytes |
| SHA-256 | 9744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d |
| Inventory | 14objects including power distribution;8IOS devices;15logical links |
| Running / startup | Equal on all8IOS devices |
| Compared with working19 | All8running and startup configurations match; all15logical links retained |
| AAA / VTY | No active AAA; HQ edge retains login local, SSH-only and SSH-MGMT |
| HQ console | Original pre-pilot state restored; no leftover login without a line password |
| CORE HSRP configuration | CORE-01 priority110, CORE-02 priority100; VIP/preempt/ACL attachments retained; no shutdown SVI |

The original file was read without modification; a private copy/archive was integrity-checked. No desktop automation or new simulator session was performed during inspection. Config equality in the saved file proves save consistency, **not** fresh device reboot/convergence/runtime behavior. The last23 save's reopening was not independently observed; the earlier22 reopening confirmation is not substituted for that evidence.

[Sanitized manifest](../evidence/lab-a-2026-11-15/closure-manifest.json). Raw final PKT, full converter JSON/XML, credentials/keys, crash dumps and the private ZIP are intentionally not published. Historical repository checkpoints01–03 are unchanged.

## AAA pilot: failed, reverted, not a completed feature

Two supplied fresh SSH outputs returned `Current privilege level is 1`, instead of the required15. Global SSH-LOCAL authentication and EXEC-authorization lists existed, but the submitted VTY section contained only the authentication binding, not the EXEC authorization binding. A correction was attempted, followed by another level1 result. No parser output proves why the binding did not take effect; **no definitive Packet Tracer bug/limitation is asserted**.

The operator rolled back AAA and reported SSH works. The first saved23 file still had login under line con0 without a line password. After the operator restored the original console state and saved again, private inspection confirmed the entire set of eight IOS configurations matches working19.

The final HQ account has explicit privilege15 in configuration, but no fresh post-rollback `show privilege` output proving a new session at15 was supplied. The pilot's wrong-password rejection also lacks a supplied result. It remains **FAILED / NOT ACCEPTED, WITHDRAWN**; the preserved baseline uses login local, not central AAA or accounting.

[Actual excerpts](../evidence/lab-a-2026-11-15/aaa-pilot-excerpts.txt) / [historical apply and corrected rollback](../configs/packet-tracer/aaa-pilot/README.md). These are not instructions to replay the failed pilot as the next task.

## Evidence carried into closure

- Direct CLI: restored CORE-01 Active110 / CORE-02 Standby100 on five VLANs; two OSPF FULL neighbors; LACP Po1(SU) with both(P) members; CORE-01 NTP stratum2 to the lab server.
- Direct CLI: fresh HQ Users PAT translations10.10.20.22→203.0.113.1 toward simulated Internet198.51.100.10. DHCP screenshot shows .22 entries for HQ Users, Guest and Branch.
- Port Security: foreign-MAC replacement on ACC-01 Fa0/5, restrict/Secure-up, violation0→2; restoring original Users service was operator-reported. This is not full MAC flooding.
- BPDU Guard: temporary switch caused Fa0/6 err-disabled, guard/disable logs reached Syslog, then port cleanup restored disabled/VLAN999. This is not a successful STP-root takeover.
- Operator collectively confirmed the most recent Users/Branch DNS/Internet/HTTPS, Guest Internet/portal-denial, Admin SSH and stage22-reopening checklist. Those are operator reports, not individual new application transcripts.
- The post-final-ACL VLAN50 priority-change test was reported; the supplied HSRP CLI captures restored roles rather than the takeover instant. ACL counters are accumulated, not a paired before/after measurement.

[Earlier evidence](../evidence/lab-a-2026-11-14/README.md), [test matrix](03-test-plan.md), [journal](04-implementation-journal.md). Simulator dates inside CLI are not the publication date or proof of correct external time.

## Open requirements, deferred tests and residual risks

The original [charter](00-project-charter.md) and architecture requirements are not rewritten or waived by closing current configuration work.

1. Rogue DHCP is **deferred / not accepted**. Configured snooping and working legitimate DHCP do not prove rogue-server blocking. The isolated A/B/C experiment has no accepted result.
2. Full STP-root takeover and MAC flooding remain separate uncompleted scenarios.
3. No full WAN/core/uplink HA acceptance: CORE-01 is the only attachment from HQ cores to the edge router. A priority-change test is not full device-failure resilience.
4. IoT lacks a test host and a resolved discrepancy between required outbound flows and the current restrictive ACL.
5. Branch switch management shares VLAN60 with users; VTY controls do not provide L2 separation.
6. Tested portal alias is portal.lab.test; approved portal.corp.lab DNS/HTTPS proof remains absent.
7. Guest internal DNS is an explicit exception. Stateless ACL established does not track sessions; same-VLAN policy, IPv6, anti-spoofing and TLS identity/trust are not fully validated.
8. Fresh per-device non-core NTP evidence, correct external clock and snooping-binding retention after restore remain unvalidated here.
9. Fresh post-rollback privilege15 and independent observation of the LAST23 reopening remain evidence gaps, notwithstanding the static file checks.

## Handoff

Keep working19/22 as private return points and the final23 archive private. Publish only sanitized documentation/evidence. No further Packet Tracer configuration is scheduled in the current baseline unless an acceptance requirement requires reopening an item.

Next is the user's project discussion, then a refreshed resource/network-isolation inventory before any authorized LabB work. Proxmox/OPNsense/Suricata/Kali/Juice Shop/Loki/Grafana/Alloy remain a separate planned environment; October host inventory is historical, not current deployment proof. CI, own detection rules, full attack/retest coverage and final portfolio release are not complete.
