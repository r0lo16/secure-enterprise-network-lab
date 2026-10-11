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
