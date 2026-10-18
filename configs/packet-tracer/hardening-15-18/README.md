# Lab A hardening packages15–18 — version2

Prepared from inspected checkpoint14 on2026-10-17; documentation updated2026-10-18 after operator application. These are **configuration deltas, not full post-stage18 snapshots**.

- 15: five switch files; SSH-MGMT on all access VTY lines and shutdown/VLAN999 on physically disconnected ports.
- 16: three access-switch files; DHCP Snooping and five fixed-MAC host-port bindings, restrict/max1.
- 17: both CORE and Branch router; explicit routed zone ACLs.
- 18: seven business devices; Syslog/NTP. Version2 removes the rejected logging trap informational command and leaves existing severity unchanged.
- rollback/: corresponding device/phase deltas. Prefer a known-good saved PKT when parser behavior or dynamic state makes rollback uncertain.

Operator reports and provided CLI show application and functional results; **not every line on every device has a fresh full export**, and attack/retests are pending. Do not confuse the original preparation instructions with current acceptance status.

Read [current status](../../../docs/05-lab-a-hardening-status.md), [policy/limitations](POLITYKA-I-OGRANICZENIA.md) and [test procedures](TESTY-I-ODBIOR.md). Apply only to the matching checkpoint14-derived lab and device by filename through local CLI. Keep a private checkpoint, stop on parser errors and test before saving. Do not replay all stages into an already-hardened or unrelated topology.

No username/password commands, RSA key generation, raw PKT or private codec tools are included. The static validation summary records95 ACL-model checks and cable exclusions; it is not runtime emulation or CI.
