# 14 — Lab B: Mini SOC dashboard and end-to-end retest (2026-12-07)

## Scope and result
Fresh operator CLI and screenshots confirm that CT215 Mini SOC receives PF, Suricata and dnsmasq logs, and the provisioned `LAB B - Mini SOC | Security Overview` dashboard displays all five main counters. All three benign custom IDS signatures were freshly observed in Loki. This is a functional observability milestone, not complete project acceptance, IPS or exploit detection. No service restart, package installation or config change was needed during the observed retest; the existing Grafana relay was reused.

## Architecture and access
CT211 CLIENT 10.77.10.10; CT212 WWW 10.77.20.10:80; CT213 DNS 10.77.20.20:53; CT214 Juice Shop DMZ 10.77.40.10:3000; CT215 SOC 10.77.30.10. OPNsense VM210 observes CLIENT/vtnet1; syslog-ng sends to Alloy TCP/1514; dnsmasq local logs forwarded by rsyslog. Loki on CT215 loopback:3100; Grafana loopback:3000. Existing stack versions and isolation are documented in report 13; not re-measured today.
Administrative access via existing PVE loopback relay and workstation SSH tunnel. The following relay invocation was attempted on PVE and returned `Address already in use` on 127.0.0.1:13001. Browser access worked; exact existing listener process was not independently inspected. Do not start a duplicate or kill an unknown process.
```bash
socat TCP-LISTEN:13001,bind=127.0.0.1,reuseaddr,fork EXEC:'pct exec 215 -- nc 127.0.0.1 3000',nofork
# Workstation access procedure (not a fresh captured SSH transcript):
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3001:127.0.0.1:13001 root@192.168.20.10
# Grafana: http://127.0.0.1:3001
ssh -N -L 127.0.0.1:8443:10.77.99.1:443 root@192.168.20.10
# OPNsense: https://127.0.0.1:8443
```

## 1. Functional test commands — Proxmox root shell
```bash
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 80
pct exec 211 -- sh -c 'printf "GET /ids-test HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80'
pct exec 213 -- systemctl is-active dnsmasq rsyslog
pct exec 211 -- dig @10.77.20.20 www.lab.test +time=2 +tries=1
pct exec 213 -- tail -n 10 /var/log/dnsmasq.log
pct exec 213 -- ss -ntp | grep 1514
pct exec 211 -- dig @10.77.20.20 ids-test.lab.test +time=2 +tries=1
pct exec 211 -- python3 -c 'import urllib.request; r=urllib.request.Request("http://shop.lab.test:3000/",headers={"User-Agent":"LABB-WEB-TEST"}); print(urllib.request.urlopen(r,timeout=5).status)'
pct exec 211 -- dig @10.77.20.20 "soc-test-$(date +%s).lab.test" +time=2 +tries=1
```
Results: TCP/80 open on repeated checks; GET /ids-test HTTP/1.0 200, body LAB B - IDS TEST OK; both DNS services active; www.lab.test NOERROR -> 10.77.20.10 in 2 ms, ids-test.lab.test NOERROR -> 10.77.20.10 in 3 ms; local dnsmasq query[A] and config records; rsyslogd TCP ESTAB 10.77.20.20:51132 -> 10.77.30.10:1514 (one older LAST-ACK also seen). Juice Shop 200; unique soc-test-1796650720.lab.test NXDOMAIN in 3 ms at 13:38:41 UTC. Fresh targeted TCP/22 command/output not supplied today; earlier logged SSH BLOCK acceptance remains valid. DNS TCP retest proposed but no fresh result supplied today.

## 2. OPNsense diagnostics — VM210 console option 8, then sh
```sh
service suricata status
ls -lh /var/log/suricata/
grep -E '"signature_id"[[:space:]]*:[[:space:]]*9000211' /var/log/suricata/eve.json | tail -n 5
grep '"signature_id":9000212' /var/log/suricata/eve.json | tail -n 3
service syslog-ng status
syslog-ng -s
sockstat -4 -c | grep 1514
syslog-ng-ctl stats | grep -Ei 'suricata|1514|dropped|queued'
syslog-ng-ctl stats | grep 'dst.network' | grep -E 'written|dropped|queued|truncated'
```
Suricata PID73083; syslog-ng PID14624; syntax check no error displayed. EVE current file 1.7K at initial check; eve.json.0 11K dated Dec6 23:00, indicating rotation. Both fresh DNS and Juice Shop alerts present locally. TCP connection 10.77.30.1 -> 10.77.30.10:1514 confirmed. At first stats snapshot destination counters written 5643 and 12; later 5659 and 13 (total 5672 cumulative destination writes), both dropped=0, queued=0, truncated_count=0, truncated_bytes=0. These counters do not prove zero loss across every stage or unique event count.

## 3. Loki direct API and troubleshooting
Initially curl failed to execute in CT215 (`No such file or directory - Failed to exec curl`). Switched to Python standard library without installing packages. Some commands copied with shell prompt/output caused command-not-found, and OPNsense-specific service/log checks on Debian PVE failed as expected; use the correct host and copy commands only. No Suricata installation on PVE is required.
Representative successful queries (run on PVE):
```bash
pct exec 215 -- python3 -c 'import urllib.request,urllib.parse,json; p=urllib.parse.urlencode({"query":"{application=\"suricata\"}","since":"30m","limit":20}); d=json.load(urllib.request.urlopen("http://127.0.0.1:3100/loki/api/v1/query_range?"+p,timeout=10)); print(json.dumps(d["data"]["result"],indent=2))'
pct exec 215 -- python3 -c 'import urllib.request,urllib.parse,json; p=urllib.parse.urlencode({"query":"{job=\"labb-syslog\"} |= \"342441426233498\"","since":"30m","limit":10}); d=json.load(urllib.request.urlopen("http://127.0.0.1:3100/loki/api/v1/query_range?"+p,timeout=10)); print(json.dumps(d["data"]["result"],indent=2))'
pct exec 215 -- python3 -c 'import urllib.request,urllib.parse,json; p=urllib.parse.urlencode({"query":"{application=\"dnsmasq\"} |= \"soc-test-1796650720.lab.test\"","since":"15m","limit":5}); d=json.load(urllib.request.urlopen("http://127.0.0.1:3100/loki/api/v1/query_range?"+p,timeout=10)); print(json.dumps(d["data"]["result"],indent=2))'
```
Additional query strings tested: `{application="dnsmasq"}`, `{application="suricata"} |= "9000211"`, `{application="suricata"} |= "9000212"`. Initially specific SID queries returned `[]`; later broad application query returned HTTP and DNS, and job/flow_id query returned Juice Shop. This proves eventual visibility of these events, not a measured ingestion delay or root cause. Rotation, query visibility/buffering, and selector/time range remain hypotheses; no restart or workaround applied.

## 4. Correlated fresh evidence (UTC)
| SID | EVE timestamp | flow_id | Source -> destination | Result |
|---|---|---|---|---|
| 9000210 | 2026-12-07T13:25:38.700942+0000 | 749953319865396 | 10.77.10.10:57358 -> 10.77.20.10:80 TCP | HTTP GET /ids-test, status 200, allowed; Loki PASS |
| 9000211 | 2026-12-07T13:32:14.680922+0000 | 1798638659362566 | 10.77.10.10:45230 -> 10.77.20.20:53 UDP | ids-test.lab.test A, allowed; matching local EVE/Loki PASS |
| 9000212 | 2026-12-07T13:38:33.673419+0000 | 342441426233498 | 10.77.10.10:54970 -> 10.77.40.10:3000 TCP | shop.lab.test User-Agent LABB-WEB-TEST, HTTP 200, allowed; matching local EVE/Loki PASS |

All three alerts use vtnet1, wire/pcap, severity 3 in EVE (syslog severity informational is different). The HTTP alert is evidenced in Loki; DNS and Juice Shop match local EVE flow IDs. Loki labels: application=suricata, host=OPNsense.internal, job=labb-syslog, environment=lab. Loki timestamp nanoseconds for the three records respectively 1796649938000000000, 1796650334000000000, 1796650713000000000; these are event timestamps, not observed arrival times.

DNS evidence, application=dnsmasq, host=labb-dns, job=labb-syslog:
```text
Dec  7 13:38:41 dnsmasq[691]: query[A] soc-test-1796650720.lab.test from 10.77.10.10
Dec  7 13:38:41 dnsmasq[691]: config soc-test-1796650720.lab.test is NXDOMAIN
```
Loki timestamps respectively 1796650721742568000 and 1796650721742781000. LABB-07 fresh DNS forwarding PASS, NXDOMAIN forwarding PASS.

## 5. Grafana screenshot observations
Dashboard `LAB B - Mini SOC | Security Overview`, folder LAB B, Last 24 hours, refresh ultimately 5s. Initial screenshot: PF blocks 2039, IDS/DNS top panels No data; next screenshot: ALLOW35, BLOCK1998, IDS1, DNS0, NXDOMAIN0. Final screenshot: ALLOW43, BLOCK2017, IDS3, DNS5, NXDOMAIN1. Security Events rolling 5m graph shows ALLOW/BLOCK/IDS/DNS; lower Top Blocked IPv4 Sources, Top IDS Signature IDs and Top DNS Domains show colored bars but labels/full results are cropped. Counts are logged events in a rolling range, not unique attacks, connections or proof of precise query semantics. A full panel/LogQL audit, unique-event accounting and home preference remain open. Screenshots supplied in conversation; binary images not attached to this report. Repeating background PF block spikes are observed, source/cause not confirmed.

## 6. Provisioning inventory — confirmed existing files, export pending
```bash
pct exec 215 -- ls -lah /etc/grafana/provisioning/dashboards/
pct exec 215 -- find /etc/grafana /var/lib/grafana -type f -name '*.json'
pct exec 215 -- ls -lah /etc/grafana/provisioning/datasources/
```
Confirmed files: `/etc/grafana/provisioning/dashboards/labb-soc.yaml` (231 bytes, Dec6 13:51); `/var/lib/grafana/labb-dashboards/labb-soc-v1.json`; `/etc/grafana/provisioning/datasources/labb-loki.yaml` (186 bytes, Dec6 09:30). GUI Make editable and file inventory support file provisioning. Exact contents, SHA256, JSON validation and deployment reproduction not supplied. Ignore bundled plugin JSON. Proposed next read-only commands (not executed/evidenced):
```bash
pct exec 215 -- cat /etc/grafana/provisioning/dashboards/labb-soc.yaml
pct exec 215 -- cat /etc/grafana/provisioning/datasources/labb-loki.yaml
pct exec 215 -- cat /var/lib/grafana/labb-dashboards/labb-soc-v1.json
pct exec 215 -- python3 -m json.tool /var/lib/grafana/labb-dashboards/labb-soc-v1.json >/dev/null
echo "EXIT CODE: $?"
pct exec 215 -- sha256sum /var/lib/grafana/labb-dashboards/labb-soc-v1.json
```
Inspect locally for credentials, tokens and sensitive URLs before sharing. After review, version exact sanitized files under configs/lab-b/grafana/ (proposed path); do not fabricate config or export Grafana DB. Document ownership/modes and datasource UID matching, validate restore separately.

## 7. Acceptance and next steps
- PASS: three fresh IDS SIDs in Loki; DNS query/NXDOMAIN ingestion; five primary dashboard counters populated; HTTP/80 and Juice Shop functional; local DNS and syslog transport observed.
- Historical PASS: targeted SSH block and initial VM210 cold boot; not fresh targeted PF-block or expanded-stack reboot acceptance today.
- Open: exact dashboard provisioning export/checksum, review all panels and LogQL, measure end-to-end visibility latency with a unique marker and monotonic polling, LABB-08 DNS query-rate anomaly detection with normal/positive/negative controls, full-stack cold boot, off-host backup, storage monitoring and manual Suricata overrides/upgrade persistence.
- After SOC baseline: controlled Kali/Nmap and attack/defend tests only on isolated lab; IPS separately; Python audit and CI; final evidence and report. No new infrastructure or public exposure needed now.

Previous reports: [DNS/DMZ/IDS](12-lab-b-dns-dmz-web-detection-2026-12-05.md), [Mini SOC setup](13-lab-b-mini-soc-pf-suricata-2026-12-06.md). Source: operator-supplied terminal excerpts and dashboard screenshots, 2026-12-07. No direct host execution by assistant.
