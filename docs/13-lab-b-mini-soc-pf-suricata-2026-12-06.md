# 13 — Lab B: Mini SOC — centralized logging and Grafana (2026-12-05–06)

## Scope and result

The isolated Proxmox Lab B now has an operational centralized logging pipeline for OPNsense PF, Suricata EVE and dnsmasq. Grafana 13.3.2 responds on loopback and its Explore UI displays actual PF logs through LABB-Loki. This is a functional mini SOC baseline, not a fully accepted SIEM, IPS deployment or completed attack/retest project. Evidence is derived from operator CLI output and screenshots in the implementation conversation; the full raw files/screenshots are not included here. Times below are UTC unless stated otherwise. Report 12 covers the preceding DNS/DMZ/HTTP work.

## 1. Architecture and isolation

| Zone | Bridge | OPNsense | Endpoint |
|---|---|---|---|
| MGMT | vmbr130 | vtnet0 10.77.99.1/30 | PVE 10.77.99.2 |
| CLIENT | vmbr110 | vtnet1 10.77.10.1/24 | CT211 .10 |
| SERVER | vmbr120 | vtnet2 10.77.20.1/24 | CT212 WWW .10; CT213 DNS .20 |
| SOC | vmbr140 | vtnet4 10.77.30.1/24 | CT215 10.77.30.10 |
| DMZ | vmbr150 | vtnet3 10.77.40.1/24 | CT214 Juice Shop .10 |

CT215 labb-soc: Debian 12, unprivileged=1, 2 vCPU, 2048 MiB RAM, 512 MiB swap, 6 GiB local-lvm, onboot=0, DNS 10.77.20.20. vmbr140 has no physical uplink or IPv4 address on PVE. VM210 has no default route in the observed routing table. Lab A remains separate.

```text
PF filterlog ---- TCP/1514 RFC5424 --+
Suricata EVE ---- TCP/1514 RFC5424 --+--> Alloy 10.77.30.10:1514
dnsmasq -> rsyslog TCP/1514 ---------+         |
                                              v
                                      Loki 127.0.0.1:3100
                                              ^
                                      Grafana 127.0.0.1:3000
                                              ^
                          local SSH tunnel + PVE loopback relay
```

SOC bridge configuration (reconstructed from applied settings):
```text
auto vmbr140
iface vmbr140 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0
```
PVE: back up /etc/network/interfaces, append only the dedicated bridge, run `ifup vmbr140`, then `qm set 210 --net4 virtio,bridge=vmbr140,firewall=0`. Do not repeat bridge creation blindly or restart all host networking. OPNsense GUI assigns opt4/vtnet4, static IPv4 10.77.30.1/24, no gateway, IPv6 None. Initial XML was correct but runtime interface had no IPv4; CT215 ARP FAILED. `configctl interface reconfigure opt4` (OPNsense) restored UP/RUNNING, connected route and ARP. ICMP remained blocked in PF (default deny); no need to allow ping. Cause of incomplete GUI application not established.

## 2. Offline installation

Downloaded grafana 13.3.2, loki 3.7.11 and alloy 1.22.0-1 amd64 DEBs on PVE using temporary signed Grafana APT source, separate lists/cache, then SHA256SUMS and pct push into CT215 /opt/labb-soc-install. All hashes matched; dpkg -i succeeded, audit clean. No permanent host APT source, no Internet egress for SOC. Loki unexpectedly started on all addresses; stopped with systemctl disable --now loki.service before configuring. Removed only transferred DEBs inside CT after verification. Host package staging retained /var/tmp/labb-soc.4FAGSP. Preserve independent backups of configs before replacement.

## 3. Loki configuration

/etc/loki/config.yml (applied):
```yaml
auth_enabled: false
server:
  http_listen_address: 127.0.0.1
  http_listen_port: 3100
  grpc_listen_address: 127.0.0.1
  grpc_listen_port: 9096
  log_level: info
common:
  instance_addr: 127.0.0.1
  path_prefix: /var/lib/loki/labb
  storage:
    filesystem:
      chunks_directory: /var/lib/loki/labb/chunks
      rules_directory: /var/lib/loki/labb/rules
  replication_factor: 1
  ring:
    kvstore:
      store: inmemory
schema_config:
  configs:
    - from: 2026-01-01
      store: tsdb
      object_store: filesystem
      schema: v13
      index:
        prefix: index_
        period: 24h
compactor:
  working_directory: /var/lib/loki/labb/compactor
  compaction_interval: 10m
  retention_enabled: true
  retention_delete_delay: 2h
  delete_request_store: filesystem
limits_config:
  retention_period: 72h
  ingestion_rate_mb: 2
  ingestion_burst_size_mb: 4
analytics:
  reporting_enabled: false
```
CT215:
```sh
install -d -m 750 -o loki -g "$(id -gn loki)" /var/lib/loki/labb
runuser -u loki -- /usr/bin/loki -config.file=/etc/loki/config.yml -verify-config=true
systemctl enable --now loki
ss -lntp
```
Loki started Dec 5 15:22:49 PID683; /ready initially 503 then 200. Direct push HTTP204 and query marker LABB-SOC-TEST-1796484311048080581 found. Retention configured, actual expiry not tested. Single local filesystem, no HA and no independent backup; auth disabled only because API is loopback-only.

## 4. Alloy

/etc/alloy/config.alloy:
```hcl
logging {
  level  = "info"
  format = "logfmt"
}
loki.relabel "syslog_labels" {
  forward_to = []
  rule {
    source_labels = ["__syslog_message_hostname"]
    target_label = "host"
  }
  rule {
    source_labels = ["__syslog_message_app_name"]
    target_label = "application"
  }
  rule {
    source_labels = ["__syslog_message_severity"]
    target_label = "severity"
  }
}
loki.source.syslog "labb" {
  listener {
    address = "10.77.30.10:1514"
    protocol = "tcp"
    syslog_format = "rfc5424"
    use_incoming_timestamp = true
    labels = {
      job = "labb-syslog",
      environment = "lab",
    }
  }
  relabel_rules = loki.relabel.syslog_labels.rules
  forward_to = [loki.write.local.receiver]
}
loki.write "local" {
  endpoint {
    url = "http://127.0.0.1:3100/loki/api/v1/push"
  }
}
```
CT215: chown root:alloy and chmod 640 config; `runuser -u alloy -- /usr/bin/alloy validate /etc/alloy/config.alloy`; `systemctl enable --now alloy`. PID735 since 15:27:03 Dec5; TCP1514 on SOC address; diagnostic 127.0.0.1:12345. Local RFC5424 octet-counted frame produced marker LABB-ALLOY-TEST-1796484493863397050 in Loki. Labels job, environment, host, application, severity. TCP syslog is plaintext and not cryptographically authenticated; source restrictions and lab isolation are compensating controls, not production-grade transport.

## 5. PF and EVE forwarding

OPNsense System > Settings > Logging > Remote: two targets LABB_SOC_FIREWALL (filterlog) and LABB_SOC_SURICATA (suricata), TCP IPv4 RFC5424 to 10.77.30.10:1514; no level/facility filters. Services > Intrusion Detection > Administration > Settings: Enable EVE syslog output on; Enable syslog alerts off. Suricata PCAP IDS remains on CLIENT only. Local EVE file /var/log/suricata/eve.json retained. Config shows syslog_eve=1, syslog=0. PF actual daily file /var/log/filter/filter_YYYYMMDD.log used because latest.log was stale. Read-only diagnostics: syslog-ng -s, syslog-ng-ctl stats, suricata --dump-config and suricata -T with active config.

PF central proof Dec5 15:31: CLIENT to APP3000 pass,in/out, DNS pass,in/out, CLIENT to DMZ22 block, DMZ to MGMT443 block. Three historical EVE JSON alerts found in Loki on Dec6 using 24-hour query:
| SID | Event UTC Dec5 | Flow | Action |
|---|---|---|---|
| 9000210 | 15:37:39.654414 | 10.77.10.10:38598 to 10.77.20.10:80 | allowed |
| 9000211 | 15:37:40.577503 | 10.77.10.10:33522 UDP to 10.77.20.20:53 | allowed |
| 9000212 | 15:37:41.519233 | 10.77.10.10:45364 to 10.77.40.10:3000 | allowed |

Initial short queries were empty. Broader query and two logger probe markers confirmed historical forwarding; exact cause of initial absence not determined. syslog-ng stats PF 2031 written, Suricata 7 written, no reported drops/queued/truncated; Alloy snapshot received/sent 2041, parsing/empty/dropped 0, batch_retries 3. Repeated idle stream timeout warnings observed; no delivery guarantee or proven data loss. Fresh unique IDS marker retest pending. Three SIDs detect benign test markers, not actual exploitation. Managed rule-file override and upgrade persistence still unresolved.

## 6. DNS forwarding (LABB-07)

CT213 uses dnsmasq /var/log/dnsmasq.log. Offline rsyslog 8.2302.0-1+deb12u2 plus libestr0/libfastjson4/liblognorm5 installed via PVE apt-get download, pct push, SHA256SUMS and dpkg -i. Staging /var/tmp/labb-rsyslog.4GIVHD on PVE and /opt/labb-rsyslog-install inside CT213. APT --no-download simulation failed, regular simulation showed 4 new packages and no upgrades/removals; dpkg succeeded. Unprivileged LXC imklog /proc/kmsg permission denied; backed up /etc/rsyslog.conf and commented out only the imklog module. dnsmasq was not restarted.

Applied /etc/rsyslog.d/60-labb-dns.conf:
```text
module(load="imfile")
ruleset(name="labb_dns_forward") {
    action(
        type="omfwd"
        target="10.77.30.10"
        port="1514"
        protocol="tcp"
        TCP_Framing="octet-counted"
        template="RSYSLOG_SyslogProtocol23Format"
        action.resumeRetryCount="-1"
        queue.type="LinkedList"
        queue.filename="labb_dns_forward"
        queue.maxDiskSpace="32m"
        queue.saveOnShutdown="on"
    )
}
input(
    type="imfile"
    File="/var/log/dnsmasq.log"
    Tag="dnsmasq:"
    Severity="info"
    Facility="local6"
    PersistStateInterval="10"
    Ruleset="labb_dns_forward"
)
```
WorkDirectory /var/spool/rsyslog. Initial TCP1514 timeout and PF vtnet2 block,in at 09:15:41–43 Dec6. Create Port(s) alias LABB_SYSLOG_PORT=1514; SERVER ingress logged IPv4 TCP pass quick rule LABB_ALLOW_DNS_SYSLOG from 10.77.20.20/32 to 10.77.30.10/32 port alias. GUI rejected destination port when protocol was not TCP/UDP; reset port to any temporarily, set TCP, then select alias. Do not save an any-port rule.

Verified active PF:
```text
pass in log quick on vtnet2 inet proto tcp from 10.77.20.20 to 10.77.30.10 port = 1514 flags S/SA keep state label "ff1435d2-90af-47ab-9f84-2d311484ebc1"
```
PVE:
```sh
pct exec 213 -- nc -n -vz -w 3 10.77.30.10 1514
pct exec 213 -- nc -n -vz -w 3 10.77.30.10 22
pct exec 213 -- nc -n -vz -w 3 10.77.30.10 3100
pct exec 213 -- rsyslogd -N1
pct exec 213 -- systemctl restart rsyslog
pct exec 213 -- ss -ntp
```
1514 open; 22 and 3100 timeout. Established rsyslog PID1146 from .20.20:44166 to .30.10:1514. Fresh per-port PF log correlation after rule edit remains to collect. imklog cleanup (executed inside CT213 after backup):
```sh
sed -i '/^[[:space:]]*module(load="imklog"/s/^/# /' /etc/rsyslog.conf
rsyslogd -N1
systemctl restart rsyslog
systemctl is-active rsyslog
systemctl is-active dnsmasq
```
Both active. Fresh E2E test from PVE:
```sh
MARKER="soc-test-$(date +%s).lab.test"
pct exec 211 -- dig @10.77.20.20 "$MARKER" +time=2 +tries=1
pct exec 213 -- grep -F "$MARKER" /var/log/dnsmasq.log
```
Observed Dec6 09:29:05 UTC: NXDOMAIN expected, 1ms. Local and Loki returned exact query:
```text
Dec  6 09:29:05 dnsmasq[691]: query[A] soc-test-1796549344.lab.test from 10.77.10.10
RESULT: PASS
```
Loki query_range polled last 300 seconds with {job="labb-syslog"} |= "soc-test-1796549344.lab.test" and checked query[A]. Labels application=dnsmasq, host=labb-dns, environment=lab, job=labb-syslog, severity=informational, detected_level=informational, service_name=dnsmasq. LABB-07 PASS. Original timestamp preserved in message; imfile can replay older entries and uses forwarding timestamp. Exactly-once delivery not claimed.

## 7. Grafana provisioning

CT215 /etc/systemd/system/grafana-server.service.d/labb.conf:
```ini
[Service]
Environment="GF_SERVER_HTTP_ADDR=127.0.0.1"
Environment="GF_SERVER_HTTP_PORT=3000"
Environment="GF_ANALYTICS_REPORTING_ENABLED=false"
Environment="GF_ANALYTICS_CHECK_FOR_UPDATES=false"
Environment="GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES=false"
Environment="GF_USERS_ALLOW_SIGN_UP=false"
Environment="GF_AUTH_ANONYMOUS_ENABLED=false"
```
/etc/grafana/provisioning/datasources/labb-loki.yaml (root:grafana 0640):
```yaml
apiVersion: 1
datasources:
  - name: LABB-Loki
    uid: labb-loki
    type: loki
    access: proxy
    url: http://127.0.0.1:3100
    isDefault: true
    editable: false
    version: 1
```
Initial systemctl enable --now grafana-server failed with exit status 226/NAMESPACE, repeated startup limit. Guest journal: Failed to set up mount namespacing: /run/systemd/unit-root/proc: Permission denied. PVE kernel: apparmor DENIED operation=mount, profile=lxc-215, fstype=proc, error=-13. First ProtectProc=default alone failed; drop-in removed (rollback). systemd 252.39-1~deb12u1. Isolated diagnostic with transient systemd-run services as grafana user running /usr/bin/true:
```sh
systemd-run --wait --collect --quiet -p User=grafana -p Group=grafana -p NoNewPrivileges=yes -p ProtectProc=invisible /usr/bin/true
```
Repeated with independent ProtectControlGroups=yes and ProtectKernelTunables=yes. Baseline exit 0; each independent directive exit 226; remaining protections combination exit 0 (ProtectSystem=full, ProtectHome, ProtectKernelLogs, ProtectKernelModules, PrivateDevices, PrivateTmp, ProtectClock, ProtectHostname). This identifies three incompatible controls in current LXC.

Applied /etc/systemd/system/grafana-server.service.d/lxc-compat.conf:
```ini
[Service]
ProtectProc=default
ProtectControlGroups=false
ProtectKernelTunables=false
```
```sh
systemctl daemon-reload
systemctl reset-failed grafana-server
systemctl start grafana-server
```
Grafana started Dec6 13:24:43 UTC PID1487, initial database migrations took longer than five seconds. Initial HTTP connection refused during migrations. Later /api/health HTTP200, database ok, version 13.3.2; ss confirms 127.0.0.1:3000. Loki and Alloy remained active. CT215 RAM 398 MiB used, 1.6 GiB available, root disk 3.3G used 2.3G free (60%). AppArmor and unprivileged container unchanged, no nesting enabled. Remaining vendor unit protections retained; three disabled controls are explicit defense-in-depth compromises, not equivalent security. Rollback: remove only lxc-compat.conf, daemon-reload; Grafana may fail until compatible configuration/VM provided.

## 8. UI access and evidence

Administrative path: PVE loopback socat relay into CT215 loopback, then SSH local forwarding from workstation (procedure provided; actual browser access proven, individual relay process output not captured):
```sh
# PVE
socat TCP-LISTEN:13001,bind=127.0.0.1,reuseaddr,fork EXEC:'pct exec 215 -- nc 127.0.0.1 3000',nofork
# workstation
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:3001:127.0.0.1:13001 root@192.168.20.10
```
Browser http://127.0.0.1:3001. This is an administrative bypass through trusted hypervisor access, not an OPNsense routed rule. Stop relay/tunnel when done. Do not publish default credentials; verify admin password changed privately.

Explore -> LABB-Loki -> Code, normal range query (not Live):
```logql
{application="filterlog"} |= ",block,in,"
{application="suricata"} | json | event_type="alert"
{application="dnsmasq"} |= "query[A]"
{job="labb-syslog"}
```
Run individually for acceptance. Screenshot Dec6 14:34 CET shows 2038 displayed lines across overlapping queries, not unique event count. Actual PF block,in vtnet4 UDP SOC 10.77.30.10 to DNS 10.77.20.20:53 at 14:26 CET, demonstrating Grafana-to-Loki log retrieval and default deny for this flow. Earlier empty Live query error is not proof of datasource failure; Live tail not separately accepted. Independent UI output for each IDS/DNS query still to capture. User asked how to save dashboard/home; procedure given, completion not evidenced.

Grafana background installer attempts grafana.com for Loki/other plugins and app updates, blocked DNS/egress; HTTP UI works despite warnings. Disable unnecessary preinstall/network activity only after checking actual version configuration. No WAN access added.

## 9. Acceptance and next steps

| Check | Status |
|---|---|
| SOC isolated bridge and gateway runtime | PASS |
| Loki push/query, Alloy RFC5424 ingestion | PASS |
| PF centralized logs | PASS |
| EVE 3/3 custom SIDs in Loki (historical Dec5) | PASS |
| LABB-07 DNS fresh E2E | PASS |
| Grafana process, database, loopback HTTP | PASS |
| Grafana Explore -> Loki PF | PASS |
| Individual DNS and IDS UI queries | Pending independent UI evidence |
| Provisioned multi-panel dashboard and home | Pending |
| LABB-08 DNS query-rate detection | Pending |
| Fresh IDS unique marker, PF new rule logs | Pending |
| Full expanded stack reboot/persistence, backups, rule update | Pending |
| Controlled attack/defense scenarios, CI and project closure | Pending |

Next: provision reproducible dashboard JSON (counts of logged events, not unique connections/attacks; inbound PF only avoids pass,in/out double count), time series, IDS signatures, DNS domains/NXDOMAIN, separate log panels. Validate LogQL against real data, then set home preference. Do not claim dashboard deployed before UI evidence. Keep untrusted lab services isolated and no public exposure. Verify plugin activity, clock alignment, retention, disk growth, loss/retry behavior, expanded-stack cold boot, off-host backups and managed Suricata rules. No full SIEM correlation, IPS prevention or production SLA claimed.
