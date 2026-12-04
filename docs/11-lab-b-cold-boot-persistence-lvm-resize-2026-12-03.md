# Lab B — Cold Boot Persistence + LVM-thin capacity extension (2026-12-03)

> **Operator-observed result: LABB-01 / LABB-02 / LABB-03 = 3/3 PASS after a controlled VM210 power-off and startup.** Evidence: user-supplied Proxmox and OPNsense CLI outputs, raw PF syslog and a new GUI Suricata alert screenshot. This demonstrates functional persistence across **one** controlled cold start, not update/upgrade persistence or IPS blocking.

## Context and scope

- Environment: Proxmox VE 8.4.x; VM210 OPNsense 26.7 (CLIENT vtnet1, SERVER vtnet2, MGMT vtnet0), CT211 Debian CLIENT 10.77.10.10, CT212 Debian HTTP SERVER 10.77.20.10.
- Previous MVP on Nov 22, and operational retest on Dec 3 before reboot: see [docs/10](10-lab-b-ids-allow-block-detect-2026-11-22.md).
- Do not confuse **PID/process running**, **signature file present**, **Suricata config validation** and **fresh alert detection**. The first three alone do not prove an IDS match after reboot.
- All times from raw filterlog explicitly use UTC (`+00:00`). OPNsense GUI times should be interpreted in the GUI's configured timezone; the screenshot's full timestamp is truncated.

## Sequence and evidence

### A. Snapshot of VM210 on local-lvm

Proxmox (`root@pve`):

```bash
qm status 210
qm config 210
qm listsnapshot 210
pvesm status
lvs -a -o lv_name,lv_size,data_percent,metadata_percent
pct status 211
pct status 212

qm snapshot 210 labb_pre_reboot_20261203 \
  --description "Lab B - working ALLOW BLOCK DETECT, Suricata SID 9000210, before reboot test"
qm listsnapshot 210
pvesm status
```

**Observed:** VM210 was running, its system disk `scsi0: local-lvm:vm-210-disk-0,size=12G`, snapshot list initially empty. Creation succeeded with `Logical volume "snap_vm-210-disk-0_labb_pre_reboot_20261203" created.` Snapshot listing showed `labb_pre_reboot_20261203`, timestamp **2026-12-03 20:58:19** as displayed by Proxmox. This is a disk snapshot **without RAM state**; not an off-host backup or proof of application-consistent recovery. Preexisting SMB backup storage was **99.66% full**, so not used.

### B. Capacity analysis and safe thin-pool extension

Observed before extension:
- `vgs -o vg_name,vg_size,vg_free`: `pve <118.24g`, `VFree 14.75g`.
- `pvesm status`: `local-lvm` 56,545,280 KiB total, 38,298,118 KiB used, 18,247,161 KiB available; **67.73%** used.
- `lvs -o lv_name,lv_size,lv_attr,data_percent,metadata_percent pve`: `pve/data <53.93g`, `Data% 67.73`, `Meta% 2.82`. Root `<39.56g`, swap `8.00g`, VM210 disk `12g` (21.13% used). A distinct snapshot LV is present.
- `findmnt -no SOURCE,FSTYPE,SIZE,AVAIL /`: `/dev/mapper/pve-root ext4 38.6G 29.3G` available displayed. The `local` directory storage is **not the VG's unallocated extents**.
- No shrinking `pve/root` or copying 30 GB from `local` was performed.

Executed on PVE:

```bash
vgcfgbackup -f /root/pve-vg-before-resize.conf pve
lvresize --size +10G --poolmetadatasize +256M pve/data

pvesm status
lvs -o lv_name,lv_size,data_percent,metadata_percent pve/data
vgs -o vg_name,vg_size,vg_free
qm status 210
qm listsnapshot 210
```

**Observed success:**
- VG metadata backup succeeded to `/root/pve-vg-before-resize.conf` (**LVM metadata only**, not a backup of VM contents).
- Thin pool data LV `<53.93 GiB -> <63.93 GiB`; metadata LV `1.00 GiB -> 1.25 GiB`. Command reported `Logical volume pve/data successfully resized`.
- `local-lvm`: 67,031,040 KiB total, 38,294,833 KiB used, 28,736,206 KiB available; **57.13%** used; metadata **2.26%**.
- VG `pve` remaining free **4.25 GiB**. VM210 remained `running`; snapshot `labb_pre_reboot_20261203` was still listed.
- Warning persists: sum of provisioned thin volumes **<94.01 GiB** exceeds pool; no automatic thin-pool expansion guard enabled. **Monitoring, capacity planning and a separate backup are outstanding.** Extending thin pool did not create an off-host backup.

### C. Controlled cold start VM210

OPNsense guest was gracefully shut down via console menu **5) Power off system**. Proxmox subsequently reported `status: stopped`. It was then started from its configured system disk (boot order `scsi0;ide2`, `onboot: 0` means host autostart is disabled):

```bash
qm status 210
if qm status 210 | grep -q 'status: stopped'; then
    qm start 210
else
    echo "VM is not stopped - start skipped"
fi
qm status 210
qm listsnapshot 210
```

**Observed:** `status: stopped` → `status: running`; pre-reboot snapshot remained present. This is an actual controlled guest power-off/start, not merely a service restart. CT211 and CT212 were not intentionally shut down.

### D. Verify OPNsense Suricata and PF after restart

Run in **OPNsense VM210 → console option 8 (Shell) → `sh`**:

```sh
service suricata status
grep 'sid:9000210' /usr/local/etc/suricata/opnsense.rules/labb-ids-test.rules
grep -A 5 '^include:' /usr/local/etc/suricata/suricata.yaml
pfctl -si | head -n 12
suricata -T -c /usr/local/etc/suricata/suricata.yaml
echo "EXIT CODE: $?"
```

**Observed:** `suricata is running as pid 77416`; rule SID 9000210 persisted in its custom file; generated YAML still includes `installed_rules.yaml` and `/usr/local/etc/suricata/conf.d/99-labb.yaml`; PF status `Enabled`; Suricata validation `EXIT CODE: 0`. It still reports `Configuration node 'rule-files' redefined` and GUI **manual overwrites**. These warnings are **not resolved** by a successful reboot.

### E. Re-run ALLOW / BLOCK / DETECT

Executed on **Proxmox** (all requests originate inside CT211):

```bash
# LABB-01: HTTP ALLOW
pct exec 211 -- sh -c 'printf "GET / HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80 | head -n 8'

# LABB-02: SSH BLOCK
pct exec 211 -- nc -n -vz -w 3 10.77.20.10 22

# LABB-03: IDS DETECT
pct exec 211 -- sh -c 'printf "GET /ids-test HTTP/1.1\r\nHost: 10.77.20.10\r\nConnection: close\r\n\r\n" | nc -n -w 5 10.77.20.10 80'
```

| Test | Fresh evidence after cold start | Decision |
|---|---|---|
| **LABB-01** | `HTTP/1.0 200 OK`, HTML from CT212, HTTP response Date **2026-12-03 20:09:51 GMT**. PF raw log additionally shows `pass,in` from CT211 to CT212:80 at 20:06:36 UTC. | **PASS** |
| **LABB-02** | After SSH probe, PF raw log `/var/log/filter/latest.log` has 3 x `match,block,in` on CLIENT/`vtnet1` for `10.77.10.10:45490 -> 10.77.20.10:22` at **20:11:17–19 UTC**, source/dest and rule tracker matching prior baseline. | **PASS** |
| **LABB-03** | CT211 GET `/ids-test` responded `HTTP/1.0 200 OK` (Date **20:12:11 GMT**), body `LAB B - IDS TEST OK`. **New alert in OPNsense GUI**: SID **9000210**, CLIENT, `10.77.10.10:34224 -> 10.77.20.10:80`, action `allowed`; older pre-reboot alert source port `59842` is visible in the same screenshot. | **PASS — PCAP IDS detection**, **not IPS blocking** |

Read the firewall proof in OPNsense:

```sh
grep '10.77.20.10' /var/log/filter/latest.log | grep ',block,in,' | tail -n 3
```

Expected 3 new lines as observed:
```text
2026-12-03T20:11:17+00:00 ... vtnet1,match,block,in,... 10.77.10.10,10.77.20.10,45490,22,...
2026-12-03T20:11:18+00:00 ... vtnet1,match,block,in,... 10.77.10.10,10.77.20.10,45490,22,...
2026-12-03T20:11:19+00:00 ... vtnet1,match,block,in,... 10.77.10.10,10.77.20.10,45490,22,...
```

In IDS GUI `Services → Intrusion Detection → Administration → Alerts`, the user screenshot (filter set to around **2026/12/03 20:12**) shows both pre- and post-reboot SID 9000210 events. The visible table timestamp is visually truncated, so the precise wall-clock alert time is correlated with the new request and GUI date selection, not claimed as a fully readable timestamp.

## Sanitized screenshots

Two screenshot references from the user session were inspected:
1. Before reboot / operational retest: SID 9000210 / port 59842, action `allowed`, CLIENT.
2. After cold boot: SID 9000210 / port 34224 alongside previous 59842, action `allowed`, CLIENT. Chrome tabs, local tunnel URL and root account header were cropped out in prepared local copies.

**Image assets are not included in this Markdown file unless separately uploaded as GitHub binary objects after privacy review.** Do not represent chat attachments or local copies as uploaded GitHub evidence merely because the above findings describe them.

## Limits and next actions

- Test result: **one observed controlled cold start, functional persistence 3/3 PASS**; updates, repeated restarts, rule changes/feeds, IPS blocking and Wazuh remain untested.
- Review manual `rule-files` override to avoid replacing OPNsense-managed rule lists; warning still present.
- Review overly broad/duplicate HTTP pass; root cause of empty Live View earlier remains unknown (raw log showed blocks).
- Preserve OPNsense XML config export and manually added Suricata files **outside host**; LVM VG metadata backup and same-pool snapshot are not enough for full disaster recovery.
- Thin pool: capacity alerting / autoextend policy requires review; keep the ~4.25 GiB VG reserve in mind. The SMB location was still nearly full.
- Next project phase: isolated Nmap recon tests → rule development and detection → hardening and retest, followed by Grafana/Loki/Alloy and portfolio evidence.


## 2026-12-04 — next-day functional confirmation after VM210 cold boot

This **additional next-day check** supplements the **2026-12-03 cold-boot 3/3 PASS** already documented above. It is not a second controlled cold boot or a repeated snapshot exercise.

**Operator-provided evidence (04 Dec, display/HTTP clocks as shown):**

| Check | Result | Interpretation |
|---|---|---|
| OPNsense management HTTPS | `curl -k ... https://10.77.99.1/` → `HTTP 200` | GUI reachable |
| LABB-01, CT211 → CT212:80 | `HTTP/1.0 200 OK`; response `Date: Fri, 04 Dec 2026 08:21:33 GMT` | **PASS — ALLOW**; service remained functional |
| LABB-02, CT211 → CT212:22 | `Connection timed out` | Consistent with policy; **no raw PF log dated 04 Dec supplied in this exchange**. Earlier confirmed `block,in` at **03 Dec 20:11:17–19 UTC**, after OPNsense boot |
| LABB-03, CT211 GET `/ids-test` | `HTTP/1.0 200 OK`, body `LAB B - IDS TEST OK`, response `Date: Fri, 04 Dec 2026 08:21:37 GMT`; matching fresh IDS GUI alert | **PASS — DETECT**, independently correlated with Suricata GUI |

The **new alert screenshot** shows:
- Timestamp displayed `2026-12-04T08:21:37.1565...` (truncated by GUI).
- SID **9000210**, action **allowed**, interface **CLIENT**.
- Source `10.77.10.10:33990` → destination `10.77.20.10:80`.
- Message `LABB DETECT HTTP ids-test`.
- Historical alerts still visible: **03 Dec ~20:12:11**, source port **34224** (post-boot) and **03 Dec ~18:54:53**, source port **59842** (pre-boot).

**OPNsense guest diagnostics (04 Dec):** `uptime` showed `up 12:17` at 08:23; `sysctl kern.boottime` reported `Thu Dec 3 20:06:10 2026`; Suricata `service suricata status` reported running PID **77416**. `suricata -T -c /usr/local/etc/suricata/suricata.yaml` returned **exit code 0** with informational `rule-files redefined`. The rule and YAML include have already been checked in the earlier report; a fresh 04 Dec rule file listing was not supplied. In the 04 Dec raw-filterlog inspection the **newest visible blocks were dated 03 Dec 20:11:17–19 UTC**. The requested December 4 `nc` timeout was not yet independently paired with a December 4 PF log entry.

The operator initially pasted `pct exec` into **OPNsense FreeBSD `sh`**, yielding `sh: pct: not found`. The original CLI results above were obtained successfully on **Proxmox `root@pve`**, where `pct` is installed. This is a command-context mistake, **not an IDS or firewall failure**.

**Current interpretation:** One controlled VM210 cold start has already been accepted with correlated PF and IDS evidence; the next-day HTTP and fresh IDS alert show continued availability/detection. The warning `manual overwrites` remains visible. This does **not** prove behavior after upgrades or managed rule feed changes, and no new binary screenshot was committed by this text update.

Next engineering step: back up manual IDS configuration off-host, then review `conf.d/99-labb.yaml` and native OPNsense rules deployment before expanding Nmap-based detection scenarios.
