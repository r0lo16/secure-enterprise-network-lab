# Implementation Journal

Record decisions and troubleshooting while the work is fresh.

## Entry template

### YYYY-MM-DD — Phase / task

**Goal:**  
**Changes made:**  
**Validation performed:**  
**Result:**  
**Problem encountered:**  
**Root cause:**  
**Fix or decision:**  
**Evidence:**  
**Next step:**

---

## Current status

Planning — Phase 0.

No network configuration should start until the requirements, threat model, naming convention, VLAN plan, addressing and acceptance criteria are reviewed.

---

### 2026-10-11 — Phase 0 / environment inventory and initial business requirements

**Goal:**  
Confirm the lab software/hardware baseline and define the initial organization scale and user access requirements before any device configuration begins.

**Changes made:**  
- Recorded Cisco Packet Tracer 9.0.1 on an HP x64 workstation.
- Recorded Proxmox VE 8.4.14 with kernel 6.8.12-16-pve.
- Confirmed the Proxmox host has one physical Ethernet port (`eno1`).
- Recorded Proxmox management on `vmbr0`, address `192.168.20.10/24`, gateway `192.168.20.1`.
- Recorded available Kali ISO and LXC templates.
- Defined the simulated organization as a medium-sized company with approximately 80–120 HQ employees and 20–30 Branch employees.
- Approved initial HQ/Branch user access requirements: DNS, HTTPS to `portal.corp.lab`, and Internet access; Management and other server services are denied by default.

**Validation performed:**  
Reviewed `pveversion`, kernel version, interface state, `/etc/network/interfaces`, memory usage, filesystem usage, Proxmox storage status and local ISO/LXC inventory.

**Result:**  
Environment inventory is sufficient to continue Phase 0. The Proxmox architecture must account for a single physical NIC and limited RAM/storage. Packet Tracer endpoint counts will represent logical user groups rather than every employee.

**Problem encountered:**  
The configured SMB backup storage was approximately 99.7% full during inventory.

**Root cause:**  
Existing backup storage capacity is nearly exhausted. Detailed remediation is outside the current Phase 0 design task.

**Fix or decision:**  
Treat the full backup target as an existing operational constraint. Do not let it block Phase 0 design, but avoid relying on it for new lab backup capacity until remediated.

**Evidence:**  
Command output captured during the Phase 0 working session; no sensitive raw host logs are committed.

**Next step:**  
Complete the remaining functional/security requirements and expand the trust-zone/threat model before defining VLAN IDs and IP addressing.
