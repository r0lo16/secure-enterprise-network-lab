# Lab B — OPNsense inter-zone ACL and HTTP/SSH evidence (2026-11-22)

> **Status as observed 2026-11-22: LABB-01 PASS; LABB-02 PASS with matching firewall logs; LABB-03 Suricata IDS alert NOT YET VERIFIED.** The evidence was provided by the lab operator in CLI excerpts and a screenshot in the project conversation. No direct remote access to the host or independent packet capture was performed by this documentation update.

## 1. Scope and relationship to earlier stages

This is a continuation of [Lab B bootstrap / VT-x incident](08-lab-b-proxmox-bootstrap-2026-11-16.md), not a replacement. Lab A (Cisco Packet Tracer) remains separate: no configuration/topology import or connectivity between the labs is assumed.

**Goal:** demonstrate selective access from an isolated test client to a test web server, enforced by a stateful OPNsense/PF firewall, and collect operator-visible evidence of allow and deny decisions.

Confirmed host and virtual devices as of the 2026-11-16 audit and subsequent 2026-11-22 tests:

| Device / interface | Configuration / role | Evidence boundary |
|---|---|---|
| Proxmox VE 8.4.14 | Bare-metal i5-6500T, initial KVM disabled by BIOS, later enabled | CLI and task screenshot; see earlier report |
| vmbr0 / eno1 | Existing Proxmox management, untouched by this Lab B work | Operator config |
| vmbr110 | Client isolated bridge, bridge-ports none | Operator config and later L2 connectivity |
| vmbr120 | Server isolated bridge, bridge-ports none | Operator config and later L2 connectivity |
| vmbr130 | Isolated management bridge, host 10.77.99.2/30 | Operator config |
| VM 210 / OPNsense | vtnet0 Management 10.77.99.1/30; vtnet1 Client 10.77.10.1/24; vtnet2 Server 10.77.20.1/24 | OPNsense console and routing tables |
| CT 211 / labb-client | 10.77.10.10/24, default via 10.77.10.1 | Proxmox pct exec output |
| CT 212 / labb-www | 10.77.20.10/24, default via 10.77.20.1 | Proxmox pct exec output |

Existing CT 100, CT 101, VM 105, the management bridge/gateway and the nearly full SMB backup store were not intentionally modified. OPNsense VM/CTs were observed running on November 16. The OPNsense console indicated an operational administrative shell; **disk installation/persistence, boot order after installation and ISO detachment were not separately demonstrated**. Do not infer these from runtime availability.

### Topology

~~~text
CT 211 labb-client                    VM 210 OPNsense PF                     CT 212 labb-www
10.77.10.10/24 -- vmbr110 -- vtnet1 10.77.10.1  [ROUTE/FILTER]  vtnet2 10.77.20.1 -- vmbr120 -- 10.77.20.10/24
                                         |
                                vtnet0 10.77.99.1/30
                                         |
                                   vmbr130
                                         |
                                 PVE 10.77.99.2/30
~~~

Management is accessed via SSH/tunnel through Proxmox. No full Kali VM is needed for these two tests. No dedicated OPNsense WAN was configured for the isolated MVP.

## 2. Hardware virtualization fault and remediation — 2026-11-16

This is also recorded in the existing [bootstrap report](08-lab-b-proxmox-bootstrap-2026-11-16.md).

**Failure:** Starting VM 210 initially produced: “KVM virtualisation configured, but not available.” Inspection showed absent vmx flag, /dev/kvm and kvm modules. Kernel message: “VMX (outside TXT) disabled by BIOS.”

**Diagnostics run on Proxmox root shell:**

~~~bash
grep -m1 -E 'vmx|svm' /proc/cpuinfo || echo "Brak flag wirtualizacji"
ls -l /dev/kvm 2>&1
lsmod | grep kvm || true
dmesg | grep -iE 'kvm|vmx|virtualization' | tail -n 25
systemd-detect-virt
qm config 210
~~~

**Remediation:** Intel Virtualization Technology (VT-x) was enabled in BIOS/UEFI, and the host restarted. The operator then verified CPU vmx, /dev/kvm, kvm_intel and kvm modules and started the VM:

~~~bash
grep -m1 -o vmx /proc/cpuinfo
ls -l /dev/kvm
lsmod | grep kvm
pct list
qm set 210 --boot 'order=ide2;scsi0'
qm start 210
qm status 210
~~~

The later status was “running”. Pasting command-output lines back into bash caused unrelated “command not found” errors; these were not a fault of Proxmox.

## 3. Interface setup and troubleshooting

The operator assigned OPNsense guest NICs through the console menu (Assign interfaces). An initial attempt entered **vnet** instead of **vtnet**, and another put vtnet0 in WAN by mistake. Both were corrected. Final mapping: **LAN → vtnet0**, **OPT1/CLIENT → vtnet1**, **OPT2/SERVER → vtnet2**, **WAN unassigned**. No LAGG or 802.1Q VLAN setup was needed on these isolated virtual bridges.

Guest shell verification (operator-supplied):

~~~sh
ifconfig vtnet1 | grep -E 'inet |status:'
ifconfig vtnet2 | grep -E 'inet |status:'
netstat -rn -f inet
pfctl -si | head -n 15
~~~

The guest reported vtnet1 10.77.10.1/24, vtnet2 10.77.20.1/24, both active; directly connected routes for 10.77.10.0/24, 10.77.20.0/24 and 10.77.99.0/30; PF status Enabled. Client/server ARP resolution matched the OPNsense virtual NICs, while ICMP echo requests to gateways timed out. **ARP proves L2 neighbor resolution; it does not alone prove IP forwarding or firewall allowance.**

~~~bash
# Proxmox root shell
pct list
pct exec 211 -- ip -4 addr show eth0
pct exec 211 -- ip -4 route
pct exec 212 -- ip -4 addr show eth0
pct exec 212 -- ip -4 route
ip -br addr show vmbr110
ip -br addr show vmbr120
ip -br addr show vmbr130
grep -A 5 -E '^iface vmbr(0|110|120|130) ' /etc/network/interfaces

pct exec 211 -- ping -c 2 -W 2 10.77.10.1
pct exec 211 -- ip neigh show dev eth0
pct exec 212 -- ping -c 2 -W 2 10.77.20.1
pct exec 212 -- ip neigh show dev eth0
~~~

OPNsense UI became available on management address 10.77.99.1 through the Proxmox host. Temporary local SSH tunnel command supplied for workstation access:

~~~bash
ssh -N -L 8443:10.77.99.1:443 root@192.168.20.10
# Workstation browser: https://localhost:8443
~~~

## 4. Service deployment — CT 212

Initial service inventory and routing verification:

~~~bash
# Proxmox shell
pct exec 211 -- ip -4 route
pct exec 211 -- sh -c 'for x in curl wget nc ping; do command -v "$x" || true; done'
pct exec 212 -- ip -4 route
pct exec 212 -- sh -c 'for x in python3 busybox nginx apache2 ss; do command -v "$x" || true; done'
pct exec 212 -- sh -c 'ss -lnt 2>/dev/null | grep ":80 " || true'
~~~

Observed: client had wget, nc, ping but **not curl**; server had python3 and ss, but no service on TCP 80. Therefore the test client used wget rather than installing curl.

The operator created /srv/labb-www/index.html (HTML lab landing page) and first attempted to background Python's http.server via nohup inside pct exec. **It did not persist**; ss did not show port 80, and localhost HTTP resulted in “Connection refused”. Do not misattribute that failure to the firewall.

The following commands were executed to create and enable a persistent systemd service *inside CT 212 only* (not on the PVE host). Service body reproduced from operator-run procedure:

~~~bash
pct exec 212 -- sh -c '
set -eu
mkdir -p /srv/labb-www
test -f /srv/labb-www/index.html || echo "<h1>Secure Enterprise Network Lab - WWW OK</h1>" > /srv/labb-www/index.html
cat > /etc/systemd/system/labb-http.service <<EOF
[Unit]
Description=Lab B HTTP Test Server
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 -m http.server 80 --bind 10.77.20.10 --directory /srv/labb-www
Restart=on-failure
RestartSec=2
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now labb-http.service
'

pct exec 212 -- systemctl --no-pager status labb-http.service
pct exec 212 -- ss -lntp
pct exec 212 -- python3 -c '
import urllib.request
r=urllib.request.urlopen("http://10.77.20.10/",timeout=5)
print("HTTP STATUS:",r.status)
print(r.read().decode())
'
~~~

**Observed:** labb-http.service “active (running)” and enabled; Python 3.11.2 listening at 10.77.20.10:80; local test returned **HTTP STATUS: 200**, with “Lab B - WWW Server - OK”. Python's http.server is a disposable demonstration server, **not production-grade**. SSHD separately listens on server TCP 22, which makes the SSH deny scenario a meaningful port-level test.

## 5. PF access-control policy and fault isolation

Two narrow rules on **CLIENT / vtnet1, incoming IPv4 TCP**:

| Evaluation | Rule description | Source | Destination | Action | Logging |
|---|---|---|---|---|---|
| Deny SSH | LABB_DENY_CLIENT_SSH | 10.77.10.10:ephemeral | 10.77.20.10:22 | BLOCK | Enabled |
| Allow HTTP | LABB_ALLOW_HTTP | 10.77.10.10:ephemeral | 10.77.20.10:80 | PASS | Enabled |

Both rules use quick evaluation and the default gateway/no special gateway. The general policy is default deny for unmatched flows. No broad “allow any” rule was requested.

**Important timeline:** After local HTTP 200, cross-subnet HTTP still timed out. Guest routing, physical bridge mappings, neighbor tables and PF enabled were verified. On OPNsense, pfctl -vvsr showed no user-defined rule on vtnet1, only anti-spoofing and default block (72 packets at one snapshot). A GUI rule that exists but is not applied cannot be credited as running. After saving/enabling and applying rules in the OPNsense firewall GUI, the CLI showed:

~~~text
block drop in log quick on vtnet1 inet proto tcp from 10.77.10.10 to 10.77.20.10 port = ssh label "c69d9883-a032-41a6-83f1-d93e48a9ce43"
pass in log quick on vtnet1 inet proto tcp from 10.77.10.10 to 10.77.20.10 port = http flags S/SA keep state label "e7615932-56e8-4f31-93c5-51819ab67485"
~~~

The hexadecimal rule labels are UI-generated UUIDs, not secrets. An additional *unscoped* HTTP pass rule was seen in pfctl output; inspect potential floating/group rule duplication later before asserting full least-privilege policy. Do not delete rules without assessing their role.

Executed read-only PF troubleshooting commands:

~~~sh
# OPNsense shell
pfctl -si | head -n 5
pfctl -sr
pfctl -vvsr
pfctl -ss | grep '10.77.' || true
pfctl -sr | grep 'vtnet1'
pfctl -sr | grep '10.77.20.10'
~~~

**Concepts for report:** “block drop in log on ! vtnet1 from 10.77.10.0/24” is an anti-spoofing rule for packets claiming the client network on a different ingress interface, not the custom SSH deny. A timed-out TCP connection alone never proves which filter caused the timeout. The live firewall log must show matching rule label, source and destination.

## 6. Acceptance testing — 2026-11-22

**Execution surface:** Proxmox root shell running commands inside CT 211; OPNsense live view collected as GUI screenshot in the user conversation. Local test on CT 212 was also observed.

### LABB-01 — HTTP permitted (PASS)

~~~bash
pct exec 211 -- wget --tries=1 --timeout=5 -S -O - http://10.77.20.10/
~~~

Observed at **2026-11-22 09:57:11 UTC**:

~~~text
Connecting to 10.77.20.10:80... connected.
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.11.2
Content-Length: 181
<h1>Secure Enterprise Network Lab</h1>
<p>Lab B - WWW Server - OK</p>
~~~

GUI Firewall → Log Files → Live View, CLIENT/In: **pass** from 10.77.10.10 (ephemeral port) to 10.77.20.10:80, matching **LABB_ALLOW_HTTP**. Corresponding SERVER/Out log shows pass. This is a functional inter-zone HTTP pass plus specific firewall log, **not proof of IDS inspection**.

### LABB-02 — SSH denied with firewall evidence (PASS)

~~~bash
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22
~~~

Observed from client: connection timed out. The server's earlier ss -lntp output showed sshd LISTEN on *:22. Crucially, screenshot of **Firewall → Log Files → Live View**, CLIENT/In (multiple timestamps around **2026-11-22 09:57:06–09:57:55**) shows **block** from **10.77.10.10** to **10.77.20.10:22**, label **LABB_DENY_CLIENT_SSH**. Therefore the denial is tied to the configured firewall rule, rather than being inferred from timeout alone.

### LABB-03 — Suricata custom alert (NOT TESTED / NOT VERIFIED)

There is **no supplied confirmed Suricata running/status output, successful loading of a custom rule, request to /ids-test, or alert SID 9000101**. Do not mark IDS/IPS working.

Proposed, not yet installed or executed:

~~~text
alert http 10.77.10.10 any -> 10.77.20.10 80 (msg:"LABB - Controlled HTTP Test"; flow:established,to_server; http.uri; content:"/ids-test"; sid:9000101; rev:1;)
~~~

**Semantics:** PF PASS/BLOCK are enforcement decisions. Suricata IDS alert is passive detection. Suricata IPS would be an independent blocking mechanism and is not yet demonstrated.

## 7. Report-ready test matrix

| Test | Input | Result | Evidence | Assessment |
|---|---|---|---|---|
| LABB-01 | CT211 wget to CT212 TCP 80 | HTTP/1.0 200 OK; index.html delivered | CLI + firewall Live View LABB_ALLOW_HTTP/pass | PASS |
| LABB-02 | CT211 nc to CT212 TCP 22 | Timeout; FW block label LABB_DENY_CLIENT_SSH; target SSHD listening | CLI + firewall Live View block screenshot | PASS |
| LABB-03 | GET /ids-test and Suricata SID9000101 | No test output | None confirmed | PENDING |

**Evidence provenance:** operator-supplied terminal snippets and UI screenshots in chat, not exported into the repository. For the final academic report, save sanitized screenshot with matching time/source/destination/action/rule; include command outputs and a short screen recording. The school network can be unreliable; decide local host versus remote access, and prepare an offline demo backup.

## 8. Known caveats and next steps

1. Confirm VM 210 boots from its installed disk and survives a controlled restart; earlier config retained ISO first in boot order.
2. Verify after reboot that the three bridges remain isolated and CT 211/212 start as planned; avoid touching CT100/101/VM105.
3. Inspect duplicate/unscoped HTTP pass rule shown in pfctl -sr before removing or modifying anything.
4. Enable Suricata in **IDS/PCAP capture mode**, monitor CLIENT/vtnet1, load and test a custom rule SID 9000101; obtain alert **without claiming IPS drop**.
5. Revisit scope retained from original project: Kali/Nmap, OWASP Juice Shop, additional rules, Loki/Grafana/Alloy, retesting/automation and risk analysis.
6. Redact access details and export evidence intentionally; no passwords, key material, raw PKT or private host backups are in this report.

## Source of this record

Operator-provided Proxmox, OPNsense and LXC CLI output, screenshot of active firewall logs, and the documented troubleshooting dialogue dated 2026-11-16–2026-11-22. This report preserves observed versus inferred state; no new commands were issued on the production host to generate it.
