# Lab B — Proxmox bootstrap and Intel VT-x troubleshooting (2026-11-16)

> **Status: infrastructure bootstrap in progress, not an accepted security demo.** This entry records user-provided Proxmox CLI and an observed VM-start error. OPNsense installation, firewall policy, Suricata, HTTP service and all three acceptance tests remain **unverified** as of this log. Lab A is a separate Packet Tracer environment; none of its configs were migrated.

## Purpose and phase boundary

Fast first demonstration: test client → OPNsense firewall / Suricata IDS → local web server, with client/server on distinct isolated Proxmox bridges and all inter-zone traffic routed through OPNsense. Three *future* pieces of evidence: (1) permitted HTTP; (2) blocked TCP connection plus firewall log; (3) controlled HTTP request to own server generating a custom Suricata alert. **An IDS alert is not a firewall block or IPS drop.**

The earlier project scope (Kali, OWASP Juice Shop, Loki, Grafana, Alloy, 3–5 IDS rules, later attack/retest scenarios and automation) is **not removed**. These components are deferred for a small initial proof of concept; none is claimed deployed.

## Host audit — operator-supplied output, 2026-11-16

| Item | Observed |
| --- | --- |
| Platform | Proxmox VE 8.4.14, kernel 6.8.12-16-pve; Intel i5-6500T / 4C4T |
| Memory | 11 GiB total; 9.3 GiB available at audit |
| Storage local-lvm | 53.93 GiB thin pool, 60.41% data use; ~21.35 GiB available |
| Storage local (same underlying SSD's root filesystem) | ~27.4 GiB available; **not** independent physical capacity |
| SMB backups | 99.66% full; not used for Lab B |
| Existing CT 100 | ubuntu-service, 1 core, 1024 MiB RAM, 24 GiB logical disk, running |
| Existing CT 101 | ubuntu-www, 2 cores, 1536 MiB RAM, 10 GiB logical disk, running |
| Existing VM 105 | kali-hp, 4 GiB RAM, 32 GiB logical disk, stopped |
| Existing management | vmbr0 via eno1, 192.168.20.10/24, default gateway 192.168.20.1 |
| ISO inventory | Kali Linux 2026.1 initially; later VM 210 config confirms attachment of OPNsense-26.7-dvd-amd64.iso |
| LXC templates | Debian 12.12, CentOS Stream 9, Ubuntu 24.10; Debian 12 chosen |

Do not move/modify/delete CT 100, CT 101, VM 105, vmbr0, management IP, gateway or backups. Never run full Kali for the basic demo unless actually needed. Beware thin-pool exhaustion and SSD use.

### Read-only audit commands supplied and executed by the operator

~~~bash
pvesm list local --content iso
pvesm list local --content vztmpl
pct config 100
pct config 101
pveversion
pvesm status
df -hT / /var/lib/vz
lvs -a -o vg_name,lv_name,lv_size,data_percent,metadata_percent
free -h
qm list
pct list
ip -br addr
ip -4 route
cat /etc/network/interfaces
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS
~~~

## Intended logical network (verify host bridges after reboot)

| Object | Bridge | Address or function | Status |
| --- | --- | --- | --- |
| Proxmox management (existing) | vmbr0, physical eno1 | 192.168.20.10/24 | Confirmed before and after host restart by management access |
| Client segment | vmbr110, no physical ports | 10.77.10.0/24 | Planned; VM/CT references observed, bridge runtime isolation not independently checked |
| Server segment | vmbr120, no physical ports | 10.77.20.0/24 | Planned; VM/CT references observed, bridge runtime isolation not independently checked |
| Lab B management | vmbr130, no physical ports | Proxmox 10.77.99.2/30 | Planned; VM interface reference observed |
| OPNsense VM 210 | net0→vmbr130; net1→vmbr110; net2→vmbr120 | Proposed management 10.77.99.1/30; client GW 10.77.10.1; server GW 10.77.20.1 | VM config observed; guest interface assignments and IP not verified |
| labb-client CT 211 | vmbr110 | 10.77.10.10/24, proposed GW 10.77.10.1 | CT exists, **stopped** after host restart; IP config to check |
| labb-www CT 212 | vmbr120 | 10.77.20.10/24, proposed GW 10.77.20.1 | CT exists, **stopped** after host restart; IP config to check |

No permanent WAN adapter on OPNsense is required for the first isolated demo. The Proxmox host is on the dedicated Lab B management bridge; the client and server bridges must have **no host IP and no physical port**. Do not claim isolation until checked. A suggested temporary SSH local-forward to the future GUI is `ssh -L 8443:10.77.99.1:443 root@192.168.20.10` (not yet verified).

### Bridge definitions supplied in the setup procedure

The operator was given an append-only bridge-creation procedure that first checked for `/etc/network/interfaces.new`, existing bridge definitions, and backed up the original file. The exact effective state should be verified; **do not blindly rerun the append commands**.

~~~text
auto vmbr110
iface vmbr110 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0

auto vmbr120
iface vmbr120 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0

auto vmbr130
iface vmbr130 inet static
    address 10.77.99.2/30
    bridge-ports none
    bridge-stp off
    bridge-fd 0
~~~

Applying network changes with `ifreload -a` can disrupt access. Verify from console / within an approved maintenance window before any further modifications; preserve original `vmbr0` and default route.

## Observed VM 210 creation/configuration

Operator screenshot showed VM `210 (labb-opnsense)` exists, but starting it initially failed. Later `qm config 210` confirmed:

~~~text
name: labb-opnsense
memory: 4096
cores: 2
sockets: 1
cpu: host
scsi0: local-lvm:vm-210-disk-0,discard=on,size=12G
ide2: local:iso/OPNsense-26.7-dvd-amd64.iso,media=cdrom,size=2052456K
net0: virtio=...,bridge=vmbr130,firewall=0
net1: virtio=...,bridge=vmbr110,firewall=0
net2: virtio=...,bridge=vmbr120,firewall=0
onboot: 0
~~~

MACs and identifiers omitted from the repository intentionally. Original VM creation command supplied in conversation (do **not** rerun: VM 210 already exists):

~~~bash
qm create 210 \
  --name labb-opnsense \
  --ostype other \
  --memory 4096 \
  --balloon 0 \
  --cores 2 \
  --sockets 1 \
  --cpu host \
  --scsihw virtio-scsi-single \
  --scsi0 local-lvm:12,discard=on \
  --ide2 local:iso/OPNsense-26.7-dvd-amd64.iso,media=cdrom \
  --net0 virtio,bridge=vmbr130,firewall=0 \
  --net1 virtio,bridge=vmbr110,firewall=0 \
  --net2 virtio,bridge=vmbr120,firewall=0 \
  --boot 'order=ide2;scsi0' \
  --onboot 0
~~~

The ISO-download and checksum instructions were supplied, and the ISO later appears attached to VM 210; **the actual download transcript and checksum success were not supplied**. Do not claim cryptographic verification or a completed guest installation.

## CT 211 / CT 212

The supplied creation workflow uses `local:vztmpl/debian-12-standard_12.12-1_amd64.tar.zst`, unprivileged containers and 2 GiB thin-provisioned root filesystems each. **Existence** is confirmed by `pct list`, but the exact container configs should be checked with `pct config 211` and `pct config 212`. After the host restart, both were observed `stopped`:

~~~text
100 running ubuntu-service
101 running ubuntu-www
211 stopped labb-client
212 stopped labb-www
~~~

Starting the containers and installing any web/client tools was *suggested*, not shown completed.

## Incident LABB-KVM-001 — VM unable to start

**Initial error** (Proxmox task viewer): `KVM virtualisation configured, but not available. Either disable in VM configuration or enable in BIOS.`

**Diagnostics executed on host:**

~~~bash
grep -m1 -E 'vmx|svm' /proc/cpuinfo || echo "Brak flag wirtualizacji"
ls -l /dev/kvm 2>&1
lsmod | grep kvm || true
dmesg | grep -iE 'kvm|vmx|virtualization' | tail -n 25
systemd-detect-virt
qm config 210
~~~

**Before fix, observed:** no `vmx` flag; `/dev/kvm` absent; no `kvm` module output; kernel explicitly reported:

~~~text
x86/cpu: VMX (outside TXT) disabled by BIOS
~~~

`systemd-detect-virt` returned `none`, supporting bare-metal Proxmox rather than nested guest. This was a **BIOS/UEFI Intel VT-x disabled** issue, **not an OPNsense/Suricata failure**.

**Remediation:** enabled Intel Virtualization Technology / VT-x in BIOS/UEFI and restarted the host (reboot interrupted CTs). No KVM emulation fallback was used.

**After fix, operator-verified:**

~~~text
=== CPU FLAGS ===
vmx
=== KVM DEVICE ===
crw-rw---- 1 root kvm 10, 232 ... /dev/kvm
=== KVM MODULES ===
kvm_intel ...
kvm ... kvm_intel
irqbypass ...
=== CONTAINERS ===
100 running ubuntu-service
101 running ubuntu-www
211 stopped labb-client
212 stopped labb-www
~~~

**Result:** KVM hardware prerequisites restored. The user then executed:

~~~bash
qm set 210 --boot 'order=ide2;scsi0'
qm start 210
~~~

The terminal showed the `qm set` update and no error after `qm start`, but **`qm status 210` and OPNsense guest console/installation output were not supplied**. Therefore classify VM start as *command issued / no error shown*, not a verified completed installation.

The extraneous `-bash: ... command not found` messages came from pasting old shell output or prompt text back into bash. They are not evidence of a Proxmox failure.

## First-demo acceptance criteria — all PENDING

| ID | Proposed test | Required evidence | State |
| --- | --- | --- | --- |
| LABB-01 | Client `curl http://10.77.20.10/` | HTTP success, firewall pass/connection evidence | Not run / no output |
| LABB-02 | Client `nc -vz -w 3 10.77.20.10 22` | Explicit firewall block log matching flow; a timeout alone is insufficient | Not run / no output |
| LABB-03 | Client `curl http://10.77.20.10/ids-test` | HTTP response + Suricata custom rule alert `sid:9000101` | Not run / no output |

Proposed (not installed) rule for the controlled HTTP test:

~~~text
alert http 10.77.10.10 any -> 10.77.20.10 80 (msg:"LABB - Controlled HTTP Test"; flow:established,to_server; http.uri; content:"/ids-test"; sid:9000101; rev:1;)
~~~

Initially run Suricata as **IDS** only; custom `alert` does not imply traffic blocking. Firewall deny is separate; IPS blocking remains a later feature.

## Next steps / verification (safe order)

1. `qm status 210`; examine VM 210 console and confirm live ISO boot and guest installation progress.
2. Confirm bridges after reboot with `ip -br addr` and `cat /etc/network/interfaces`, specifically `bridge-ports none` and unchanged `vmbr0`.
3. Check `pct config 211` and `pct config 212`, then start only test CTs if resources allow.
4. Install OPNsense and assign management/client/server interfaces **by observed guest mapping**, not assumptions; install web service in CT 212.
5. Implement narrow pass/deny firewall policy, enable log on block, add/test the custom IDS rule; capture three independent proof records.
6. Produce offline video/screenshots/logs for school presentation, redact sensitive host details before publication. Decide whether the host will travel or be reached over Tailscale; school network may be unstable.
7. Revisit original scope: Juice Shop, Kali (only as needed), Loki/Grafana/Alloy, additional IDS rules, retests, automation/Terraform learning. Do not mark these cancelled or complete.

## Source and disclosure

Source: user-provided CLI audit, VM configuration and Proxmox task-viewer screenshot in the project chat on 2026-11-16. No direct host shell access was used by the documentation update. This file is a sanitized text reconstruction, **not a verified replayable script**, packet capture or proof of security tests. Do not commit PKT, host backups, secrets, authentication tokens, full hardware identifiers or sensitive production configuration.
