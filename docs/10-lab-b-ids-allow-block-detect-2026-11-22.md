# Lab B — completed ALLOW / BLOCK / DETECT MVP (2026-11-22)

> **Evidence status (operator-supplied, 2026-11-22): LABB-01 PASS, LABB-02 PASS, LABB-03 PASS.** All results below derive from CLI output and OPNsense screenshots shared by the operator. No independent remote inspection, pcap, cold-boot verification, or IPS drop test was performed. This **closes the three-test demonstration MVP**, not the entire Secure Enterprise Network Lab scope.

## Relation to prior documentation

- [08 — Proxmox bootstrap and Intel VT-x/BIOS troubleshooting](08-lab-b-proxmox-bootstrap-2026-11-16.md) retains the original installation history.
- [09 — firewall ACL and HTTP/SSH evidence](09-lab-b-firewall-acl-evidence-2026-11-22.md) is the *earlier snapshot*, when Suricata detection was still unverified; the older proposed SID **9000101** was **not** the signature proven in this session.
- Lab A Packet Tracer remains independent; no live network or configuration import from PKT.

## Verified isolated topology

| Resource | Runtime / role | Network |
|---|---|---|
| PVE vmbr110 | Linux bridge, no physical port | CLIENT / 10.77.10.0/24 |
| PVE vmbr120 | Linux bridge, no physical port | SERVER / 10.77.20.0/24 |
| PVE vmbr130 | Isolated management bridge | 10.77.99.0/30 |
| VM 210 | OPNsense 26.7, 2 vCPU, 4096 MiB, 12 GiB, running | vtnet0 management; vtnet1 CLIENT; vtnet2 SERVER |
| CT 211 | Debian client, 1 vCPU, 256 MiB, 2 GiB, running | 10.77.10.10/24 via 10.77.10.1 |
| CT 212 | Debian WWW, 1 vCPU, 512 MiB, 2 GiB, running | 10.77.20.10/24 via 10.77.20.1 |

Previously running CT 100/101 and stopped Kali VM 105 were not intentionally changed. 2026-11-22 inventory showed ~5.3 GiB RAM *available*, ~18.3 GB free in local-lvm, and SMB backup storage ~99.66% full. Do not use that SMB store as a new backup target without freeing capacity safely.

The successful packet path is CT 211 -> vmbr110 -> OPNsense PF/Suricata vtnet1 -> OPNsense routing -> vmbr120 -> CT 212. No dedicated WAN/Internet connection is required for this MVP.

## Three acceptance tests

| ID | Reproducible input | Observed result | Source evidence | Decision |
|---|---|---|---|---|
| LABB-01 | Client HTTP GET to server TCP 80 | `HTTP/1.0 200 OK`; HTML `Lab B - WWW Server - OK` | Operator CLI; earlier GUI `LABB_ALLOW_HTTP` pass | **PASS — connectivity** |
| LABB-02 | Client TCP SYN to server TCP 22 | `Connection timed out`; server `ss` showed `*:22` listening | Firewall Live View: CLIENT/In, `block`, `LABB_DENY_CLIENT_SSH`, src 10.77.10.10, dst 10.77.20.10:22 | **PASS — PF blocking** |
| LABB-03 | Client GET `/ids-test` to TCP 80 | `HTTP/1.0 200 OK` and `LAB B - IDS TEST OK`; matching Suricata SID **9000210** in Alerts | Operator screenshot: Interface CLIENT, Action `allowed`, src 10.77.10.10, dst 10.77.20.10:80 | **PASS — IDS detection, not prevention** |

**Important distinction:** The OPNsense firewall's **block** log demonstrates access-control enforcement. Suricata's `allowed` alert demonstrates **passive detection** in PCAP IDS mode: the malicious-looking *test marker* was inspected, but the connection was not blocked by IPS. This was a benign marker for the lab's own web server, **not an exploit**.

### Re-run from the Proxmox host (commands execute inside CT 211)

```bash
# ALLOW: HTTP response and HTML evidence (netcat is already installed).
pct exec 211 -- sh -c '
printf "GET / HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" |
nc -n -w 5 10.77.20.10 80 | head -n 20
'

# BLOCK: expect timeout, then read OPNsense firewall Live View for LABB_DENY_CLIENT_SSH.
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22

# DETECT: this is an HTTP test request, NOT a shell command on OPNsense.
pct exec 211 -- sh -c '
printf "GET /ids-test HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" |
nc -n -w 5 10.77.20.10 80
'
```

Observed test endpoint body: `LAB B - IDS TEST OK`. Its HTTP 200 response is only service evidence; the separate Suricata alert is required for a DETECT pass.

### Confirmed IDS configuration and rule

OPNsense 26.7 process (operator's shell):

```text
/usr/local/bin/suricata -D --pcap=vtnet1 --pidfile /var/run/suricata.pid -c /usr/local/etc/suricata/suricata.yaml
```

Custom signature that was checked by `suricata -T -S`, then linked to active rule loading:

```suricata
alert http 10.77.10.10 any -> 10.77.20.10 80 (msg:"LABB DETECT HTTP ids-test"; flow:established,to_server; http.uri; content:"/ids-test"; sid:9000210; rev:1;)
```

Custom rule file: `/root/labb-ids-test.rules`; installed copy at `/usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules`. A manual override `/usr/local/etc/suricata/conf.d/99-labb.yaml` was used to specify both the OPNsense-managed rules file and this custom file:

```yaml
%YAML 1.1
---
rule-files:
  - OPNsense.rules
  - labb-ids-test.rules
```

Diagnostics and change control performed within **OPNsense Shell -> sh**:

```sh
opnsense-version
service suricata status
ps auxww | grep '[s]uricata'
cat /usr/local/etc/suricata/installed_rules.yaml
grep -A 8 '^include:' /usr/local/etc/suricata/suricata.yaml
suricata -T -c /usr/local/etc/suricata/suricata.yaml -S /root/labb-ids-test.rules
echo "EXIT CODE: $?"     # observed 0; syntax test alone != live load
# The operator followed the custom rule install/config template reload and IDS restart procedure:
configctl template reload OPNsense/IDS
configctl ids restart
```

The **final OPNsense UI screenshot** shows SID 9000210, CLIENT, src 10.77.10.10, dst 10.77.20.10:80, action `allowed`. The UI also shows a banner warning that **manual overwrites may interfere with GUI settings**. This warning is **open technical debt**.

## Troubleshooting / errors and resolutions

| Incident or symptom | Diagnosis supported by evidence | Resolution and lesson |
|---|---|---|
| VM would not start: `KVM virtualisation configured, but not available` (earlier phase) | `VMX (outside TXT) disabled by BIOS`, KVM device/modules absent | Enable Intel VT-x in BIOS and restart; verify `vmx`, `/dev/kvm`, `kvm_intel`. History remains in doc 08. |
| VM interface assignment typo `vnet` vs `vtnet`; incorrect initial WAN assignment | Guest/Proxmox NIC naming mismatch | Reassign LAN=vtnet0, CLIENT=vtnet1, SERVER=vtnet2, WAN unassigned. See doc 09. |
| Server responded locally but not from client | Initial `nohup python3 -m http.server` process exited; later firewall CLIENT rule not applied | Run `labb-http.service` using systemd inside CT 212; confirm `ss -lnt`; save/apply OPNsense rules and verify PF/Live View. |
| `curl not installed` on CT 211 | Client image lacks curl; not a network problem | Use `nc` to send HTTP manually or use existing `wget`. |
| `nc ... 22` returned `Connection timed out` | Timeout alone cannot attribute cause; server port 22 is listening | Confirm explicit firewall Live View log `LABB_DENY_CLIENT_SSH` with matching addresses/port. Retransmissions explain repeated entries. |
| Browser panel unreachable with ZeroOmega | SSH SOCKS5 profile and HTTP target are separate considerations; SSH tunnel establishment != guest availability | Two valid paths: `ssh -N -D 127.0.0.1:1080 <user>@<PVE-host>` with SOCKS5 ZeroOmega rule for guest, or `ssh -N -L 127.0.0.1:8443:<IDS-mgmt-IP>:443 <user>@<PVE-host>`, opening `https://127.0.0.1:8443` directly. Verify target itself exists before diagnosing proxy. Host/address deliberately omitted from this version. |
| `ls: 2: No such file or directory` | OPNsense console uses csh/tcsh with different redirection syntax than POSIX sh | Enter `sh` first, then run `2>/dev/null` commands. |
| `GET /ids-test HTTP/1.1` entered at shell prompt | Raw HTTP request line is not a shell command | Send it via `printf ... | nc` from **CT 211**. |
| `suricata -T -S ...` returned `EXIT CODE: 0` but Alerts showed `No results found` | Signature file validated but was **not loaded**; `installed_rules.yaml` only listed `OPNsense.rules`, and custom config/rule were **MISSING** | Install rule to active directory, add manual YAML override, regenerate config, validate, restart IDS, issue fresh request from CT 211. Final Alerts confirmed SID 9000210. |
| `eve.json` initially 0 bytes | No alert output before loading active custom rule | Final GUI confirms an alert; JSON log retention and export still require separate verification. |
| `Configuration contains manual overwrites` UI banner | Manual rule-files override is present; could conflict with future GUI changes or feeds | Preserve working snapshot, audit future rule update behavior, adopt native supported custom-rule deployment if suitable, and retest after reload/reboot. |

**Chronology:** Earlier doc 09 used a *proposed* SID **9000101** and `LABB-03 PENDING`. The signature actually used and **observed** on 2026-11-22 is SID **9000210**. Do not conflate those IDs or retroactively claim the old rule ran. Some console copy/paste output was interleaved; the meaningful individual command outputs and final screenshot are the evidence, not a clean transcript of every intermediate keystroke.

## Operational risks / remaining scope

1. Verify persistent loading of SID 9000210 after controlled service reload, configuration regeneration, OPNsense update and VM cold restart. **Not yet verified**.
2. The manual YAML `rule-files` list may replace instead of append to OPNsense-generated lists, suppressing newly enabled managed rules: **review before enabling new feeds**. The banner warning is expected, not proof of safe persistence.
3. Revisit the earlier broad/duplicate HTTP pass rule and firewall least privilege only after inspection, not by speculative deletion.
4. Save **sanitized copies** of screenshots for PASS/BLOCK/DETECT, command outputs, and a short offline demo video. The original screenshots are operator-provided chat evidence; do not claim they are currently committed as binary artifacts.
5. Lab A residual requirements remain open. Additional Lab B scope (Kali, Juice Shop, 3–5 signatures total, Loki/Grafana/Alloy, attacks/retests, CI, audit, Terraform as optional learning) is **deferred, not completed or removed**.
6. Plan school demo resilience (local physical PVE vs VPN/SSH remote connection); record a fallback demo because school networking is unreliable.
7. Do not commit raw PKT, credentials/private keys, unsanitized administrative screenshots, or internal host backup files.

## Evidence provenance

- Operator-provided Proxmox/CT configuration and CLI outputs (2026-11-22).
- OPNsense Firewall → Log Files → Live View, action `block`, `LABB_DENY_CLIENT_SSH` (operator pasted log lines).
- OPNsense Services → Intrusion Detection → Administration → Alerts **screenshot**, SID 9000210 / action `allowed` (operator supplied).
- The repository text documents the screenshots' content, but **binary images are not part of this change** unless added separately after privacy review.


## 2026-12-03 — operational retest (11 days after initial MVP)

> **Retest: LABB-01 PASS / LABB-02 PASS / LABB-03 PASS.** Evidence supplied by operator (Proxmox CLI, OPNsense raw filter log, IDS GUI). No controlled VM reboot, cold-boot verification, IPS blocking or independent packet capture has been demonstrated.

| ID | Input / response | Independent evidence | Outcome |
|---|---|---|---|
| LABB-01 | CT211 GET `/` → CT212 `10.77.20.10:80`: `HTTP/1.0 200 OK`, HTML Lab B | PF `pass,in` on `vtnet1` at `2026-12-03T18:54:49+00:00` | **PASS — ALLOW** |
| LABB-02 | CT211 TCP 22: `Connection timed out` | `/var/log/filter/latest.log`: `match,block,in` on `vtnet1`, `10.77.10.10:39614 -> 10.77.20.10:22` at `18:54:50–52 UTC`; another blocked attempt at `18:59:37–39 UTC` from source port `58902` | **PASS — PF BLOCK** |
| LABB-03 | CT211 GET `/ids-test` → CT212: HTTP 200, body `LAB B - IDS TEST OK` | IDS Alerts screenshot, `2026-12-03 18:54:53` as displayed: SID **9000210**, CLIENT, `10.77.10.10:59842 -> 10.77.20.10:80`, signature `LABB DETECT HTTP ids-test`, action `allowed` | **PASS — PCAP IDS DETECT; NOT IPS DROP** |

PF log times above include explicit UTC offset (+00:00). The IDS screenshot's displayed clock is not assumed to be UTC. This was a controlled lab HTTP marker, not an exploit.

### Reproduce — run on Proxmox (`root@pve`)

```bash
pct exec 211 -- sh -c 'printf "GET / HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80 | head -n 12'
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22
pct exec 211 -- sh -c 'printf "GET /ids-test HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80'
```

Read filter evidence on **OPNsense** (VM210 → Shell → `sh`):

```sh
ls -lh /var/log/filter/
grep '10.77.20.10' /var/log/filter/latest.log | tail -n 20
```

OPNsense Live View appeared empty, but `/var/log/filter/filter_20261203.log` existed (and `latest.log` pointed to it) and held `block,in` events. Thus packet blocking **and file logging** were confirmed despite the GUI view. The specific reason the GUI showed nothing **has not been established**.

### Suricata configuration persistence check — without VM restart

- OPNsense 26.7: Suricata reported running (PID 57830 at observation time).
- Rule file `/usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules` still existed and contained SID `9000210`.
- `/usr/local/etc/suricata/conf.d/99-labb.yaml` still existed, specifying `OPNsense.rules` and `labb-ids-test.rules`.
- Generated `suricata.yaml` includes both `installed_rules.yaml` and `/usr/local/etc/suricata/conf.d/99-labb.yaml`; base `installed_rules.yaml` listed only `OPNsense.rules`.
- `suricata -T -c /usr/local/etc/suricata/suricata.yaml` returned `EXIT CODE: 0`; `rule-files redefined` and GUI `manual overwrites` warnings remain. Potential conflicts with later managed rulesets **not resolved**.

### Command mistakes diagnosed in this retest

| Symptom | Cause and correction |
|---|---|
| `Unit suricata.service could not be found`, `suricata: command not found` (127) | Suricata commands were run on Proxmox Debian instead of OPNsense FreeBSD. Use VM210 shell for `service suricata`. |
| `root@OPNsense:~: Command not found`, `Info:: Too many arguments`, `DOCTYPE: Event not found` | Terminal prompts, prior command output or HTML were pasted as commands. Paste **only** commands. |
| `Unmatched '''`, `Invalid null command`, HTTP 400 | Proxmox `pct exec`/Bash pipeline was pasted into OPNsense `csh`; incomplete HTTP request resulted. Run `pct` on Proxmox and send the request from CT211. |
| SSH timeout with empty Live View | A timeout alone is not evidence of policy. The corresponding OPNsense raw `filterlog` showed `match,block,in` on TCP 22. |

### Open verification / remediation

1. Safe backup (do not use previously ~99.66%-full SMB target), then **controlled OPNsense reboot and repeat three tests**. Current 11-day gap does **not** prove cold-boot persistence.
2. Review `conf.d/99-labb.yaml` before adding managed IDS rules; its `rule-files` definition can replace the generated rule list.
3. Investigate empty Live View, inspect duplicate/broad HTTP PASS rule, prepare sanitized screenshots and offline demonstration.
4. Planned Kali, Juice Shop, observability and expanded scenarios remain pending. No new binary screenshot was committed by this text update.
