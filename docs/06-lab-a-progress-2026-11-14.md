# Lab A — historical progress snapshot, 2026-11-14

> Superseded status: see the [2026-11-15 baseline closure report](07-lab-a-baseline-closure-2026-11-15.md). The AAA pilot below subsequently failed privilege acceptance and was reverted; the actual final23 file has now been inspected. This page preserves the state known before those results.

Updated **2026-11-14 (Europe/Warsaw)**. **Operational baseline, final acceptance in progress.** This report supersedes the pending-status descriptions in the historical stage14–18 snapshot where explicitly stated. It does not claim the entire project or Lab B is complete.

## What is being done now

The next/current implementation task is the **stage23 guarded local AAA pilot on HQ-RTR-EDGE-01**. Credential-free apply/rollback procedures are prepared. The operator has not yet supplied results proving application, bad-password rejection, a new privilege15 SSH session or persistence after reopening the final file.

The pilot uses named SSH-LOCAL login and EXEC-authorization method lists with the existing local account database on VTY0–4. It preserves SSH-only/source restrictions and does not configure RADIUS/TACACS+, command authorization, accounting or central AAA. Existing login local on the rest of the network is not relabeled as a completed fleet-wide AAA deployment.

After the pilot: receive its results and actual final checkpoint path, inspect the saved file, and document acceptance/limitations. No fresh stage23 configuration output or binary exists in this evidence set.

## Confirmed progress since stage18

| Area | What the evidence supports | Evidence boundary |
|---|---|---|
| Port Security | ACC-01 Fa0/5 maximum1/restrict; replacing the permitted Users host produced a foreign source MAC and violation count0→2 while the port remained Secure-up | CLI and failed-ping report; original Users service restored according to operator. Not a full MAC-flooding scenario |
| BPDU Guard | Temporary switch caused Fa0/6 err-disabled; server log screenshot shows BLOCK_BPDUGUARD and ERR_DISABLE; cleanup returned Fa0/6 to disabled/VLAN999 | Typed port state plus inspected screenshots. Full screenshot binaries are not published. No successful STP-root takeover claim |
| HSRP final state | CORE-01 Active110 and CORE-02 Standby100 for VLAN10/20/30/40/50 | Direct final CLI. Temporary CORE-02 Active during the new priority-change test is operator-reported, not directly captured in the submitted output |
| Guest ACL | CORE-02 has VIP-echo4, simulated-Internet-echo4, DNS-UDP1 and private10/8-deny757 matches | Accumulated counters, not before/after test deltas; do not attribute every hit to the controlled failover |
| Routing / LACP | CORE-01 has OSPF neighbors2.2.2.2 and3.3.3.3 FULL; Po1(SU), Fa0/23(P), Fa0/24(P) | Supplied CLI after the test |
| NTP | CORE-01 synchronized stratum2 to10.10.30.10 | Latest supplied reference time is laboratory2026-10-18, not the current calendar date; both CORE had earlier direct synchronization evidence |
| DHCP | Router table contains HQ Users10.10.20.22, Guest10.10.50.22, Branch10.20.60.22 | Transcription of supplied screenshot, not proof all three renewed in this latest session |
| PAT | Four fresh ICMP entries translate10.10.20.22 to203.0.113.1 toward198.51.100.10; insideGi0/0,Gi0/1 and outsideGi0/2 | Supplied text CLI. Entries had previously been absent; expired-translations19 is consistent with aging but is not a unique proof of the earlier cause |
| Final application checklist | Users HQ/Branch DNS/Internet-by-name and HTTPS portal.lab.test; Guest Internet/portal denial; Admin SSH to CORE-01 and Branch switch | Collective operator confirmation “dziala”, not new individual endpoint transcripts |
| Reopening stage22 | Covered by the same collective checklist confirmation | No independently inspected stage22 file/path/hash yet |

## Recovery without rebuilding the shared configuration

Packet Tracer9.0.1.0858 failed while loading later checkpoints20/21. Preference reset and reinstall/restart attempts did not establish a fix. The operator identified **LabA_19_port_security_test.pkt** as opening successfully.

Private, read-only authenticated decoding and XML comparison established:

- Checkpoint19:111458bytes,14 objects including power distribution,15 links,eight IOS devices.
- Checkpoint21:115960bytes,16 objects,15 links; adds disconnected TEST-PC and TEST-SW.
- Every shared IOS running-config and startup-config is identical19/21. Running and startup also match within19.
- The15 logical cable endpoints match despite different record order.
- Inspected PVE.HYDRA.01 interface/module, gateway, DNS, HTTP/HTTPS, NTP, Syslog, DHCP and server-file settings match.
- Other differences include saved host/interface state, timing, flash content on two switches, physical-view data and window settings.

A **byte-identical copy of19**, not a rewritten21, was prepared as the recovery base. This preserves the inspected configuration, but does not prove which changed object or saved state caused the crash. TEST-SW is not established as the culprit. No desktop automation, live simulator run or modification of original saves was performed by the documentation process.

[Sanitized comparison metadata](../evidence/lab-a-2026-11-14/recovery-comparison.json). Raw PKT, full exported JSON/XML and crash dumps remain private and are not published.

## Deferred and unfinished work

- **Rogue DHCP:** deferred / not accepted. A separate three-device A/B/C experiment was prepared, but a lone DHCP-request-failed report does not identify its phase or prove protection. No result is invented; positive DHCP service and configured snooping are separate facts.
- **Full offensive scenarios:** BPDU Guard and foreign-MAC checks do not close full STP root-takeover or MAC-flooding tests.
- **HSRP acceptance scope:** the priority-change experiment was reported; direct temporary-active CLI and before/after counter deltas are missing. No whole-core outage, access-uplink failure or full WAN redundancy acceptance is claimed. CORE-01 remains the only HQ edge uplink.
- **Local AAA:** procedure ready, execution/test results and final save inspection pending. Central AAA/accounting remains absent.
- **Requirements/evidence gaps:** approved portal.corp.lab alias/test remains unproven (working tested alias:portal.lab.test); IoT has no test host and its outbound-policy discrepancy remains unresolved; Branch management shares VLAN60 with users. These are open scope decisions/residual risks, not silently removed requirements.
- **Other limitations:** non-core per-device fresh NTP CLI, real-world clock accuracy, IPv6, same-VLAN filtering, anti-spoofing, TLS certificate identity/trust and DHCP-snooping binding retention are not newly validated.
- **Separate phases:** Lab B/Proxmox deployment, Suricata rules and attack/detection evidence, CI/automation and final release remain unfinished. No GNS3 migration or technical LabA–LabB connection occurred.

## Evidence and privacy

- [Supplied excerpts, observations and evidence levels](../evidence/lab-a-2026-11-14/README.md).
- [Updated test matrix](03-test-plan.md) and [implementation journal](04-implementation-journal.md).
- [AAA pilot, prerequisites and rollback](../configs/packet-tracer/aaa-pilot/README.md).
- [Historical stages14–18](05-lab-a-hardening-status.md).

The evidence date above is the documentation consolidation date. CLI output retains the simulator's own timestamps. No raw credential-bearing configs, passwords/hashes, RSA keys, full converter export, personal filesystem paths or screenshot binaries are included in this update. Historical repository binaries are unchanged.

