# Lab A — historical hardening status through stage18

> Historical snapshot, 2026-10-18. For current recovery, control-test and AAA-pilot status, read the [2026-11-14 progress report](06-lab-a-progress-2026-11-14.md). Pending items below reflect the earlier evidence date, not a fresh claim that all remain untested.

Updated **2026-10-18 (Europe/Warsaw)**. Lab A is operational, but **not finally accepted**. Lab B deployment, attacks/detections and CI are not claimed by this update.

## Evidence boundaries

- Offline authenticated inspection: supplied checkpoint14, Packet Tracer9.0.1.0858, 101092bytes, 14device objects including power distribution, 15links, eight IOS configs.
- SHA-256: `2384e7a554b033f3ed8b0272efc055dedc612bab56cfdc8bcec37e37d326d58f`.
- All eight running/startup line sets matched in that source. This does **not** prove persistence of later stages15–18.
- Later evidence is operator-supplied CLI, operator confirmations, and screenshots inspected in the conversation. No new desktop session or live simulation was performed during documentation publication.
- Checkpoint18 save was instructed; its existence/content/hash have **not** been independently inspected. No raw PKT or full current device backups are included in this commit.
- Screenshots are described accurately but remain in the source conversation rather than this repository. Published CLI files are supplied excerpts, not fabricated command runs.

## Baseline carried forward from stages07–14

HQ VLANs/trunks, Rapid PVST, LACP EtherChannel, SVI/HSRP, Branch/WAN, OSPF and simulated Internet/PAT were built and functionally exercised. Both CORE have SVIs .2/.3, VIP .1, normal HSRP110/100 with preempt. One CORE-01 uplink reaches HQ edge; CORE-02 uses core transit VLAN901.

Central DHCP on HQ edge serves Users HQ, Guest and Branch, excluding .1–.20 in each /24. Both HQ relays use10.255.0.6; Branch relay uses10.255.0.1, another interface of that same router. Server10.10.30.10 supplies internal DNS/HTTPS and now NTP/Syslog.

Original HQ Users PC was repurposed as Admin. A distinct new Users PC was added on ACC-01 Fa0/5, with Admin on Fa0/4. They must remain separate for positive/negative management tests. Client leases change; latest supplied renewals used .22 in each user/guest subnet.

HTTPS under portal.lab.test was confirmed from Users/Branch and blocked from Guest. Guest DNS to internal10.10.30.10 is an explicit exception, not absolute denial of all HQ traffic. The approved portal.corp.lab alias remains to be evidenced.

## Stage15 — SSH and unused ports

SSH v2 with local authentication, 60second authentication timeout, three retries and five-minute idle timeout was configured on the seven business devices. SSH-MGMT permits only10.10.10.10 on VTY. Access-switch ACL/VTY outputs show both ranges0–4 and5–15 protected; supplied counters show permit and deny hits. Operator confirmed new Admin logins and Users rejection.

Unused physical switch ports were assigned VLAN999 and shutdown. Offline validation excluded every cable endpoint from the shutdown list. Supplied access-switch outputs confirm visible disabled ports; output stops at Fa0/21 and is not full fresh evidence for all switch/core interfaces. ACC-01 Fa0/1 is the old, disconnected Users attachment and is intentionally parked; current Users is Fa0/5.

## Stage16 — DHCP Snooping and Port Security

Snooping is applied at the three access switches with trusted infrastructure uplinks only; Option82 insertion is disabled for the existing DHCP relay design. Port Security uses the five host MACs read from the source file, maximum1 and restrict. No Port Security on trunks or EtherChannel.

Supplied CLI confirms:
- HQ Users10.10.20.22 at Fa0/5 and Guest10.10.50.22 at Fa0/3 in snooping binding table.
- Branch10.20.60.22 at Fa0/2 in its binding table.
- Five protected host ports, one secure address each, zero violations.
- Correct masks/gateways/DNS after DHCP renewal, internet.lab.test resolution and ICMP4/4 from all three clients.

These are positive service/baseline tests, **not proof of rogue-server or foreign-MAC blocking**. HQ binding lease fields displayed0; retention/relearning has not been verified.

## Stage17 — inter-zone ACLs

The supplied deltas install inbound LABA-MGMT-IN, LABA-USERS-IN, LABA-SERVERS-IN, LABA-IOT-IN and LABA-GUEST-IN on corresponding SVIs of both CORE, and LABA-BRANCH-IN on Branch Gi0/1. DHCP, DNS, approved HTTPS, diagnostic responses to Admin and HSRPv1 control packets have explicit handling.

The operator reported:
- Users HQ and Branch: DNS/Internet/HTTPS allowed; server ICMP blocked.
- HQ Users: Management ICMP blocked.
- Guest: simulated Internet allowed, internal portal blocked.
- Admin: access to all seven business devices retained.

Post-change per-rule ACL counter deltas were requested but not supplied; these functional results are operator reports, not new observed counters. Initial Guest and SSH tests did supply counters at earlier stages.

CORE-01 CLI confirms both OSPF neighbors FULL, normal HSRP roles and LACP Po1(SU) with both member ports(P). Post-final-ACL failover has not been tested.

## Stage18 — Syslog and NTP

All business clients were instructed to use server10.10.30.10. The CORE-01 parser rejected logging trap informational. The replacement v2 package **omits severity configuration**, preserving the existing setting. show logging then evidenced level informational without a successful trap-level change; do not infer that the rejected command applied.

Both CORE directly show synchronized stratum2 with reference10.10.30.10. CORE-02 was initially unsynchronized/never updated, then selected the configured peer and synchronized without an ACL change. Individual CLI for the other five devices is still missing; fleet stratum2 was reported by the operator and should be confirmed device by device before final acceptance.

The final Syslog screenshot contains seven source addresses:10.10.30.2,10.10.30.3,10.10.10.11,10.10.10.12,10.20.60.2,10.255.0.6,10.255.0.2. A harmless description change on the disconnected, shutdown CORE-01 Fa0/3 generated the final received SYS-5-CONFIG_I row. Restore its original UNUSED-BLACKHOLE description before saving.

Older server rows show stale dates. The fresh CORE-01 message and CORE NTP reference show2026-10-16; this demonstrates internal synchronization, not correct real-world time on2026-10-18. Authentication/encryption for Syslog/NTP is not claimed.

## Configuration and validation artifacts

- [Version2 deltas and usage](../configs/packet-tracer/hardening-15-18/README.md):18 apply files and18 rollback files.
- [Traffic policy and limitations](../configs/packet-tracer/hardening-15-18/POLITYKA-I-OGRANICZENIA.md).
- [Acceptance procedures](../configs/packet-tracer/hardening-15-18/TESTY-I-ODBIOR.md).
- [Static validation summary](../configs/packet-tracer/hardening-15-18/validation-summary.json): cable/port checks and95 ACL logical-model tests, **not IOS parser/runtime emulation**.
- [Supplied CLI and screenshot observations](../evidence/lab-a-2026-10-18/README.md).

The deltas are based on inspected checkpoint14 and subsequent operator changes. They are not complete post-stage18 running-config exports and must not be blindly replayed on arbitrary networks. No credentials, RSA keys or raw PKT were published.

## Remaining work

- Controlled rogue-DHCP, foreign-MAC and BPDU-Guard tests with baseline/retest evidence; actual MAC flooding is not replaced by a zero-violation counter.
- Post-ACL HSRP election/failure and access-uplink tests. A full CORE-01 outage is expected to cut WAN with the current single uplink.
- Local AAA capability/pilot, new-login and console recovery checks. login local is not central AAA/accounting.
- Fresh checkpoint18 inspection and reload/persistence checks; restore the temporary port description.
- Confirm per-device NTP results, lab clock accuracy and fresh dated log entries.
- Evidence for portal.corp.lab and its intended HTTPS session; TLS certificate trust/identity is not validated.
- IoT host/test coverage and reconciliation of Internet access: approved matrix allows required outbound flows, package17 currently denies them. Do not silently rewrite the requirement.
- Branch management shares VLAN60 with users; VTY restriction does not create L2 isolation. Decide separate VLAN or documented residual risk.
- Voice is excluded by the approved architecture, not a missing implementation task.
- IPv6, anti-spoofing and same-VLAN policy enforcement are not validated; stateless ACL established only checks flags, not connection state.
- CI/configuration audit, sanitized evidence release and Lab B implementation/testing remain separate work.

GNS3 was discussed for future emulation; no migration or connection between Lab A and Lab B was performed.

