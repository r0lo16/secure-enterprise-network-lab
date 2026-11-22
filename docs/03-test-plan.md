# Test Plan and Evidence Matrix

Every security claim must be supported by repeatable evidence.

## Test cycle

1. Record the baseline configuration and expected result.
2. Run the controlled test.
3. Capture network, system and security evidence.
4. Apply the control or detection rule.
5. Repeat the same test with the same inputs.
6. Compare the results and record residual risk.

## Evidence matrix

| ID | Scenario | Baseline result | Detection expected | Mitigation | Retest result | Evidence path | Status |
|---|---|---|---|---|---|---|---|
| PT-L2-01 | Rogue DHCP | No accepted baseline | Switch/client symptoms | DHCP Snooping | Not accepted | [Current notes](../evidence/lab-a-2026-11-14/README.md) | Deferred |
| PT-L2-02 | STP root takeover | TBD | Root/topology change | BPDU Guard/root controls | TBD | `evidence/pt-l2-02/` | Planned |
| PT-L2-03 | MAC flooding | TBD | MAC/port anomaly | Port Security | TBD | `evidence/pt-l2-03/` | Planned |
| PVE-01 | Port scan | TBD | Suricata/firewall log | Zone policy | TBD | `evidence/pve-01/` | Planned |
| PVE-02 | SSH guessing | TBD | Auth failures/alert | Mgmt restriction | TBD | `evidence/pve-02/` | Planned |
| PVE-03 | Web attack | TBD | IDS/app evidence | DMZ/IPS rule | TBD | `evidence/pve-03/` | Planned |
| PVE-04 | IoT lateral movement | TBD | Denied flow | Default deny | TBD | `evidence/pve-04/` | Planned |

## Evidence rules

- Use synthetic accounts and data.
- Redact IPs or identifiers if they expose a real environment.
- Never store passwords, keys, cookies or tokens.
- Name screenshots and logs with the test ID and timestamp.
- Preserve commands, inputs, expected results and actual results.


## Historical functional/control snapshot — 2026-10-18

The following rows preserve evidence available on that date. The dated 2026-11-14 update below supersedes pending statuses where explicitly stated; it does not retroactively change the original results.

| ID | Test | Evidence level | Result / limitation |
|---|---|---|---|
| PT-14-01 | DHCP HQ Users / Guest / Branch | CLI supplied | 10.10.20.22, 10.10.50.22, 10.20.60.22; /24 gateways and DNS correct; all Internet pings 4/4 |
| PT-15-01 | Admin SSH / non-admin rejection | Operator report + access-switch ACL counters/config | Functional PASS reported for seven devices; access-switch VTY 0–15 and permit/deny hits supplied |
| PT-15-02 | Unused ports disabled / VLAN999 | CLI supplied, output ends at Fa0/21 | Visible unused ports correct; offline stage-14 cable map verified exclusions; not a full fresh output for every core port |
| PT-16-01 | DHCP Snooping bindings | CLI supplied | HQ VLAN20/Fa0/5 and VLAN50/Fa0/3, Branch VLAN60/Fa0/2 |
| PT-16-02 | Port Security baseline | CLI supplied | Five host ports: one MAC each, restrict, zero violations; foreign-MAC blocking NOT tested |
| PT-17-01 | Users/Branch DNS, Internet and HTTPS | Operator report | Allow tests passed under portal.lab.test |
| PT-17-02 | Users/Branch server ping and HQ Users Management ping | Operator report | Block tests passed; post-change per-rule deny deltas not supplied |
| PT-17-03 | Guest Internet allowed / portal denied; Admin SSH retained | Operator report | Functional results match intended policy; not a stateful-firewall validation |
| PT-17-04 | Current routing/aggregation | CLI supplied | CORE-01 OSPF neighbors FULL; Po1(SU), Fa0/23(P), Fa0/24(P); earlier HSRP five Active groups |
| PT-18-01 | CORE NTP | CLI supplied | Both CORE synchronized, stratum2, reference10.10.30.10; selected association |
| PT-18-02 | Other five NTP clients | Operator report; device-by-device evidence open | Fleet stratum2 reported in colloquial wording; obtain current individual outputs before final acceptance |
| PT-18-03 | Central Syslog reception | Screenshot observed; image retained in chat, not uploaded here | Six original sources plus new CORE-01 10.10.30.2 row13 confirms seven senders |
| PT-18-04 | Lab time accuracy | Open | NTP reference and new log date2026-10-16; not verified against real time2026-10-18 |
| PT-PEND-01 | Approved HTTPS name portal.corp.lab | Open | Alias addition requested; no explicit new DNS record/test evidence supplied |
| PT-PEND-02 | Control effectiveness / failover | Open | Rogue DHCP, foreign MAC, BPDU Guard, STP and post-ACL HSRP failure tests pending |

These rows do not close the offensive scenario matrix above. A successful lease is not proof that rogue DHCP is blocked; zero Port Security violations is not an attack/retest. Timeouts/refusals alone do not prove which ACL enforced the decision. Historical HSRP priority tests predate the final ACL package and do not prove survival of a full CORE-01 outage.

The HQ snooping lease field displayed 0 seconds while Branch displayed86400; clients worked, but binding retention/relearning after renewal/reload still needs checking. Static Admin/server hosts are not expected in the dynamic binding table.

See [evidence and exact CLI](../evidence/lab-a-2026-10-18/README.md) and [remaining acceptance work](05-lab-a-hardening-status.md#remaining-work).

## Historical acceptance snapshot — 2026-11-14

Stage23 and artifact statuses in this snapshot are superseded by the 2026-11-15 closure update below. Earlier recorded CLI and test boundaries remain unchanged.

Evidence labels: **CLI** = supplied text; **image** = inspected conversation screenshot (not uploaded); **offline** = authenticated file/XML comparison, not runtime; **reported** = operator confirmation.

| ID | Check | Result and evidence level | Boundary |
|---|---|---|---|
| PT-19-MAC | Unauthorized replacement PC on ACC-01 Fa0/5 | CLI: maximum1, restrict, Secure-up, foreign source MAC, violation count0→2; foreign PC ping failed | MAC admission check, NOT a full MAC-flooding attack |
| PT-19-RESTORE | Original Users host reconnected | Reported: gateway and Internet reachability restored | No new post-restore packet capture |
| PT-20-BPDU | Temporary switch on ACC-01 Fa0/6 | CLI: err-disabled; image: BLOCK_BPDUGUARD and ERR_DISABLE reception | Does NOT prove successful STP root takeover |
| PT-20-CLEANUP | Remove test link / park port | CLI: Fa0/6 disabled/VLAN999; actual Users/Admin/server and uplinks remain connected | Test configuration is not carried forward as a production endpoint |
| PT-21-RECOVERY | Compare working19 / failing21 | Offline: eight shared IOS running/startup sets match; same15 links; inspected server settings match | Root cause unknown; runtime-safe status of19 is operator-reported |
| PT-22-HSRP-END | Restore normal HSRP roles | CLI: CORE-01 Active110, CORE-02 Standby100, all five VLANs | No direct CLI of the temporary CORE-02 Active instant supplied |
| PT-22-HSRP-RETEST | VLAN50 priority-change experiment after final ACLs | Reported performed under guided procedure; later collective service checklist confirmed | No before/after ACL-counter pair or direct takeover snapshot; not full-core/WAN HA |
| PT-22-ACL | CORE-02 Guest enforcement | CLI: VIP echo4, simulated-Internet echo4, DNS UDP1, private10/8 deny757 | Accumulated hits, NOT a measured per-test counter delta |
| PT-22-CORE | OSPF, LACP, CORE-01 NTP | CLI: two neighbors FULL; Po1(SU), two(P); stratum2/ref10.10.30.10 | NTP reference is laboratory2026-10-18, not current real-world date |
| PT-22-DHCP | Router DHCP allocation table | Image transcription: HQ Users10.10.20.22, Guest10.10.50.22, Branch10.20.60.22 | Does not independently prove fresh DHCP renewal at this moment |
| PT-22-PAT | HQ Users → ISP loopback | CLI: four ICMP translations20.22→203.0.113.1 toward198.51.100.10, correct inside/outside | Fresh evidence for HQ Users; Branch/Guest service acceptance separately reported |
| PT-22-SERVICES | Users/Branch Internet-by-name + HTTPS; Guest Internet/portal denial; Admin SSH CORE-01/Branch switch | Collectively reported working by operator | No new per-endpoint application screenshots or individual transcripts supplied |
| PT-22-REOPEN | New stage22 save reopens | Covered by operator's collective confirmation | Current stage22 binary/path/hash not independently inspected |
| PT-23-AAA | Named local login/EXEC lists on HQ edge only | **Instructions ready / results pending** | No configuration application, bad-password rejection, privilege15 or persistence PASS claimed |
| PT-L2-01 | Rogue DHCP blocking | **Deferred / not accepted** | Single request-failed observation lacks accepted A/B/C controls |

The PT-L2-02 full root-takeover and PT-L2-03 full MAC-flooding rows remain planned. The two narrower admission/guard checks above must not be used to mark those broader attacks complete.

Next acceptance: the [guarded local AAA pilot](../configs/packet-tracer/aaa-pilot/README.md) and final checkpoint review. [Current report](06-lab-a-progress-2026-11-14.md) / [evidence](../evidence/lab-a-2026-11-14/README.md).


## Baseline closure update — 2026-11-15

| ID | Check | Outcome / evidence | Remaining boundary |
|---|---|---|---|
| PT-23-AAA-LOGIN | Local AAA pilot login/EXEC | SSH login succeeded but two supplied outputs returned privilege1, not required15: **FAILED / NOT ACCEPTED** | Global method list existed, VTY EXEC binding absent in supplied output; no parser trace proves the cause |
| PT-23-AAA-NEG | Wrong-password rejection | **Not evidenced** | Do not infer PASS from successful correct-password login |
| PT-23-ROLLBACK | Restore previous access configuration | Final PKT: no active AAA, VTY login local / SSH-only / SSH-MGMT; operator reports SSH works | No fresh post-rollback show privilege15 transcript supplied |
| PT-23-CONSOLE | Clean up rollback residue | First save left console login without line password; last save restores exact original console config | Restores this lab's prior unauthenticated console, not a production hardening recommendation |
| PT-23-PERSIST | Save integrity | Offline: running=startup and equals working19 on8/8 IOS devices; all15 logical links retained | Not a fresh power-cycle, reload/convergence or runtime test |
| PT-23-ARTIFACT | Final checkpoint | Filename/size/version/SHA recorded in [manifest](../evidence/lab-a-2026-11-15/closure-manifest.json); private archive integrity checked | No raw PKT/archive published; no independent observation of reopening the LAST23 save |
| PT-SCOPE-CLOSE | Current baseline configuration work | Closed by operator with documented limitations | NOT full original-security-scope or full-project acceptance; rogue DHCP deferred, broader attacks and other requirements remain open |

The [closure report](07-lab-a-baseline-closure-2026-11-15.md) is the current status entry point. Historical pending rows above are not instructions to rerun the failed pilot. No requirement, threat scenario or unperformed test is silently removed.


## Lab B MVP verification — 2026-11-22 (current)

This new observation supersedes **only** the 2026-11-16 pending status for LABB-01 and LABB-02 in the bootstrap report; all earlier scope is preserved.

| ID | Test | Command (Proxmox root shell, inside CT 211) | Observed result | Evidence | Status |
|---|---|---|---|---|---|
| LABB-01 | Client → WWW TCP/80 | `pct exec 211 -- wget --tries=1 --timeout=5 -S -O - http://10.77.20.10/` | HTTP/1.0 200 OK, delivered lab HTML | Operator CLI and Firewall Live View CLIENT/In LABB_ALLOW_HTTP/pass | **PASS** |
| LABB-02 | Client → WWW SSH TCP/22 | `pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22` | Timeout; sshd shown listening at destination | Firewall Live View CLIENT/In LABB_DENY_CLIENT_SSH/block, matching 10.77.10.10 → 10.77.20.10:22 | **PASS** |
| LABB-03 | Controlled HTTP request triggers Suricata SID 9000101 | To be performed | No reported IDS alert | Missing | **PENDING** |

Detailed timeline, remediation, PF diagnostics, systemd service and command history: [Lab B ACL evidence report](09-lab-b-firewall-acl-evidence-2026-11-22.md).

**Evidence limitations:** screenshot and terminal snippets were shared in the project conversation; no independent packet capture, export to repo, confirmed IPS block, or reboot persistence test. The duplicate broader HTTP pass rule needs review. An IDS alert is not equivalent to a firewall block.
