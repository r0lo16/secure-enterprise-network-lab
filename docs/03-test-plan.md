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
| PT-L2-01 | Rogue DHCP | TBD | Switch/client symptoms | DHCP Snooping | TBD | `evidence/pt-l2-01/` | Planned |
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


## Functional and control-configuration results — 2026-10-18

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
