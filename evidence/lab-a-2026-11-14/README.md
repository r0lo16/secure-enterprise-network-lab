# Lab A — consolidated evidence, 2026-11-14

This folder records evidence supplied in the working conversation since the stage18 report, not fresh commands run by the documentation publisher. Times shown inside output are simulator time, not the collection/publication date.

## Files

- [CLI excerpts](cli-excerpts.txt): directly supplied CORE final-state / ACL and HQ edge NAT text; DHCP is explicitly labeled a screenshot transcription. Selected lines may omit unrelated output, but counts/addresses are not invented.
- [Recovery metadata](recovery-comparison.json): private file hashes, sizes and comparison results, no raw configs/credentials or full native XML/JSON.
- [Current report](../../docs/06-lab-a-progress-2026-11-14.md) and [test matrix](../../docs/03-test-plan.md).
- [Pending AAA pilot](../../configs/packet-tracer/aaa-pilot/README.md): instructions, NOT execution evidence.

## Port Security — direct CLI plus operator reports

On HQ-SW-ACC-01 Fa0/5, the initial supplied CLI showed maximum1, configured addresses1, sticky0, restrict, Secure-up and violation count0. Original allowed Users MAC:0001.42C5.C19D.

After replacement with TEST-PC (MAC00D0.BAE4.8EA9), the supplied CLI showed:

```text
Port Security              : Enabled
Port Status                : Secure-up
Violation Mode             : Restrict
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Configured MAC Addresses   : 1
Sticky MAC Addresses       : 0
Last Source Address:Vlan   : 00D0.BAE4.8EA9:20
Security Violation Count   : 2
```

Foreign host had static10.10.20.19/24, gateway10.10.20.1, and its ping timed out. After reconnecting the original Users PC, the operator confirmed gateway and internet.lab.test reachability. This is a controlled foreign-MAC admission check, not evidence of a full MAC-flooding attack.

## BPDU Guard — typed state and image observations

The supplied interface-status output showed ACC-01 Fa0/6 named BPDU-GUARD-TEST, err-disabled in VLAN20. The server Syslog screenshot displayed source10.10.10.11 with visible message prefixes:

- `%SPANTREE-2-BLOCK_BPDUGUARD: Received ...`
- `%PM-4-ERR_DISABLE: bpduguard error detecte...`

Those message cells were truncated; no unseen suffix is reconstructed here. Their displayed lab timestamp was2026-10-17 06:29:24.513AM. The screenshot confirms central receipt of the guard/disable events, not a successfully completed STP root takeover.

Subsequent typed cleanup output shows Fa0/6 UNUSED-BLACKHOLE, disabled, VLAN999. Existing serverFa0/2, GuestFa0/3, AdminFa0/4, UsersFa0/5 and Gi0/1–2 trunks remained connected. Screenshot binaries remain in the original conversation and are not uploaded here.

## HSRP and functional acceptance — keep evidence levels separate

The operator reported performing the guided VLAN50 priority110→90→110 test. The supplied final CLI directly establishes restored roles (CORE-01 Active110, CORE-02 Standby100), OSPF FULL/LACP/NTP and CORE-02 ACL totals. It does not show CORE-02 Active during takeover and contains no paired pre/post ACL totals.

After the checklist covering Users/Branch DNS/Internet/HTTPS, Guest Internet/portal denial, Admin new SSH to CORE-01 and Branch switch, and reopening stage22, the operator collectively replied “dziala”. These are reported outcomes, not five independently supplied transcripts. The actual new stage22 binary/path/hash is not available to this update.

No claim of whole-CORE-01/WAN failover is made: the current design has a single HQ edge attachment via CORE-01.

## Deferred / pending

- Rogue-DHCP experiment: one reported request-failed symptom; no accepted A/B/C sequence, phase-specific proof or isolation test completion. Deferred, NOT PASS.
- Stage23 AAA: apply/rollback prepared; no runtime result, wrong-password rejection, new privilege15 session or final-save inspection received.
- Full STP-root takeover/MAC flooding, IoT validation, remaining per-device NTP evidence, approved portal alias and scope reconciliation remain open.

No raw PKT, full converter JSON/XML, passwords, hashes of passwords, RSA keys, crash dumps, private host inventory or personal paths are committed.
