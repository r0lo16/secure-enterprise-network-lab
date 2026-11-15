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

As of2026-11-15, configuration work on the present Lab A baseline is closed and privately archived with explicit limitations. Final checkpoint23 was inspected offline: running/startup and working19 configs match on8/8 IOS devices; the console residue is removed. The local AAA pilot failed privilege15 acceptance and was reverted to login local. Rogue DHCP is deferred. Full original security acceptance, Lab B and CI remain unfinished. [Current closure report](07-lab-a-baseline-closure-2026-11-15.md).

Historical entries below retain the state known at their date; the dated current report supersedes their old next-step lists.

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

---

### 2026-10-11 — Phase 0 / Lab A and Lab B separation decision

**Goal:**  
Clarify whether the Packet Tracer and Proxmox environments need to be technically integrated.

**Changes made:**  
- Declared Lab A (Cisco Packet Tracer) and Lab B (Proxmox) as separate technical environments within one project.
- Defined Lab A as the Cisco L2/L3 design and network-control validation environment.
- Defined Lab B as the real firewall, IDS/IPS, logging and controlled offensive-testing environment.
- Explicitly excluded routed links, tunnels, bridges or traffic exchange between Packet Tracer and Proxmox.
- Confirmed that both environments share only the logical security model, methodology, documentation and evidence repository.

**Validation performed:**  
Reviewed the project scope against the intended capabilities of Packet Tracer and the isolated Proxmox lab.

**Result:**  
The architecture is intentionally split into two complementary labs. No technical synchronization between Packet Tracer and Proxmox is required.

**Problem encountered:**  
The previous wording could be interpreted as if both labs were expected to form one connected network.

**Root cause:**  
Project documentation described shared trust zones and methodology without explicitly stating the lack of network integration.

**Fix or decision:**  
Document the separation as an intentional architecture decision. Keep naming, trust concepts, policies and test methodology consistent, but keep all traffic and configuration local to each lab.

**Evidence:**  
Updated architecture documentation and corresponding Notion pages.

**Next step:**  
Continue Phase 0 with device and interface naming conventions.

---

### 2026-10-12 — Lab A / topology and interface bring-up

**Goal:** Build a readable HQ–Branch–ISP topology and verify cabling before VLAN and IP configuration.

**Changes made:**
- Arranged eight network devices: two 3560 core switches, three 2960 access switches and three 2911 routers. Preserved ten network links and the existing power distribution device.
- Enabled HQ router Gi0/0–2, Branch router Gi0/0–1 and ISP router Gi0/0.
- Preserved the actual access-switch ports rather than silently changing cabling.

**Validation performed:** User-supplied CLI outputs from `show interfaces status`, `show cdp neighbors` and `show ip interface brief`.
- HQ Gi0/0, Gi0/1 and Gi0/2: up/up; CDP confirms CORE-01 Gi0/1, BR Gi0/0 and ISP Gi0/0 respectively.
- BR Gi0/0 and Gi0/1: up/up. ISP Gi0/0: up/up.
- ACC-01 Gi0/1 → CORE-01 Fa0/1; Gi0/2 → CORE-02 Fa0/1 (CDP).
- ACC-02 Fa0/1 → CORE-01 Fa0/2; Fa0/2 → CORE-02 Fa0/2 (CDP); both local ports negotiated 100 Mb/s full duplex.
- CORE-01 Fa0/23 → CORE-02 Fa0/23 and Fa0/24 → Fa0/24 (CDP).
- BR Gi0/1 → BR-SW-ACC-01 Fa0/1 is recorded in the decoded project; the switch-side CDP output was not collected.
- HQ startup-config save confirmed by [OK]. Startup-config saves on BR/ISP have not been evidenced in the conversation.

**Result:** Cabling and router interface bring-up are verified to the extent above. This is not an IP reachability or security acceptance test. Router addresses remain unassigned; VLANs, trunks, EtherChannel, routing and security controls have not been configured in this session.

**Problem and fix:** The PKA container held three network snapshots, two empty, and opened an empty workspace. Extracted the populated network as a standalone PKT and verified devices and links visually in Packet Tracer 9.0.1. Only eight device X/Y coordinates were altered before extraction; the populated network was otherwise preserved.

**Artifact status:** The local `projekt-uporzadkowany.pkt` inspected during this update still contains shutdown router interfaces and predates the CLI bring-up. It is not attached as the latest checkpoint. The current saved PKT is pending.

**Next step:** Save the current project and router configurations, archive the verified PKT, then reconcile the approved VLAN/addressing plan before configuring VLANs and trunks.


### 2026-10-12 — Verified PKT checkpoint archived

Recovered the six enabled router ports in both running-config and startup-config from the last verified session. Opened the repaired model in Packet Tracer 9.0.1 and checked router interface status and CDP on HQ, BR, ISP and both CORE switches. All six used router interfaces were up/up; CDP confirmed all ten network links, including BR Gi0/1 to BR-SW-ACC-01 Fa0/1. CORE-01 was the VLAN 1 STP root; CORE-02 Fa0/23 was Root FWD and Fa0/24, Fa0/1 and Fa0/2 were Altn BLK. EtherChannel is not configured yet.

The user saved the verified model as [LabA_01_topologia_sprawdzona.pkt](../labs/packet-tracer/LabA_01_topologia_sprawdzona.pkt). Decoded the saved file and confirmed 9 devices (8 network devices plus power distribution), 10 links, and the six enabled ports in both running and startup configuration. This supersedes the earlier pending-artifact status.

- Artifact commit: fcc06dfe3f8cd78a033a5a5ece32690715b11d77
- SHA-256: e58c8cc6e6cce93f0de98fd400bd229f92a9eabd202b8b4267847fd73b210d36
- No IP reachability/security tests yet: addressing, VLANs, trunks and routing remain next steps.


### 2026-10-12 — VLAN databases created

Created VLANs 10 MANAGEMENT, 20 USERS-HQ, 30 SERVERS, 40 IOT, 50 GUEST and 999 BLACKHOLE on both HQ CORE and both HQ ACC switches. Created VLANs 60 USERS-BR and 999 BLACKHOLE on BR-SW-ACC-01.

Validation: user-provided show vlan brief outputs from all five switches; decoded saved PKT and verified each switch's current ENGINE/VLANS database. All expected IDs and names are present. The checkpoint contains 9 devices and 10 links. User CLI outputs show physical ports still in VLAN 1; trunks and endpoint assignments are not part of this step. No IP reachability test performed.

Artifact: [LabA_02_topologia_sprawdzona.pkt](../labs/packet-tracer/LabA_02_topologia_sprawdzona.pkt), preserving the user's filename. Artifact commit: a0404f4cce20669f396b41353241aff01b89ccce. SHA-256: 7bea2d8c9598855123a4142601b3673f7813876fd7faa49da12b87d3d3d40b93.

Next: configure and verify HQ switch trunks, then EtherChannel and subsequent L3 work according to the approved design.


### 2026-10-14 — Lab A / HQ trunks, EtherChannel and STP

**Goal:** Build the HQ Layer 2 backbone before IP addressing.

**Changes made:**
- 802.1Q trunks (native VLAN 999, allowed VLANs 10,20,30,40,50) on ACC-01 Gi0/1-2, ACC-02 Fa0/1-2, CORE-01 Fa0/1-2 and CORE-02 Fa0/1-2.
- LACP EtherChannel Po1 between CORE-01 and CORE-02 (Fa0/23-24), same trunk settings.
- Rapid PVST+ on the four HQ switches; CORE-01 root primary, CORE-02 root secondary for VLANs 1,10,20,30,40,50.

**Validation performed:** show interfaces trunk (ACC-01, ACC-02, CORE-01, CORE-02), show etherchannel summary (CORE-01, CORE-02), show spanning-tree vlan 10 (CORE-01, ACC-01, ACC-02).
- All trunks show "trunking" with native VLAN 999.
- Po1(SU) with Fa0/23(P), Fa0/24(P) on both cores.
- CORE-01 is root for VLAN 10; each ACC switch has one Root FWD and one Altn BLK uplink.

**Problem encountered:** CDP native VLAN mismatch on ACC-02 Fa0/2 / CORE-02 Fa0/2.
**Root cause:** CORE-02 Fa0/2 was not yet configured (native VLAN 1).
**Fix:** Applied the same trunk settings on CORE-02 Fa0/2.

**Not yet verified:** STP output on CORE-02, VLANs other than 10, IP reachability, BR trunk to router.
**Evidence:** [LabA_03_trunki_stp.pkt] (SHA-256: <uzupełnię po sprawdzeniu pliku>).
**Next step:** Decide where the VLAN gateways live (CORE-01 SVIs vs HQ router), then addressing and inter-VLAN routing.


### 2026-10-14–15 — HQ/Branch functional baseline

Built SVI/HSRP, Guest ACL, VLAN901 core transit, Branch VLAN60 and routed WAN, OSPF area0, default route and PAT with ISP loopback198.51.100.10. Operator supplied adjacency/ping/NAT results and reported end-to-end connectivity. HSRP priority-change test passed; SVI-shutdown behavior was inconclusive and does not prove a simulator defect. No full-core WAN HA claim.

### 2026-10-15–18 — Stages14–18 / DHCP, HTTPS, management and hardening

**Changes:** Central DHCP/relays and Guest DNS exception; distinct Admin/Users hosts; SSH v2 and source restrictions on seven business devices; unused-port parking/shutdown; access-layer snooping and five fixed-MAC Port Security bindings; routed zone ACLs; server-based Syslog/NTP.

**Evidence:** Offline stage14 inspection plus operator CLI/reports and screenshots. [Current report](05-lab-a-hardening-status.md), [test matrix](03-test-plan.md), [exact CLI excerpts](../evidence/lab-a-2026-10-18/README.md).

**Troubleshooting:** SSH/configuration-mode mistakes were corrected without changing passwords. CORE-01 rejected logging trap informational; package18 v2 preserves the existing severity. NTP CORE-02 transitioned from never-updated to synchronized with no ACL rewrite. Final Syslog screenshot confirms all seven sources after a controlled description-change message on CORE-01.

**Limitations:** NTP references laboratory2026-10-16. Remaining five NTP clients are operator-reported, not independently supplied per-device CLI. New portal.corp.lab alias/test, checkpoint18 persistence and final port-description restoration are not independently evidenced. No raw PKT/credentials are included. Attack/retest scenarios and AAA have not been completed.

**Next:** Save/check latest checkpoint, control-effectiveness tests, post-ACL failover and approved-scope reconciliation, then automation and Lab B. No GNS3 migration was performed.

### 2026-11-14 — Consolidated progress / recovery, controls and final acceptance

**Goal:** Record the work since the stage18 snapshot and the actual current task without treating planned steps as completed tests.

**Evidence added:** Port Security restrict violation0→2 with a replacement host; BPDU Guard err-disabled plus server log observations and port cleanup; restored HSRP roles on both CORE, OSPF FULL, LACP and CORE-01 NTP; DHCP screenshot and fresh HQ Users PAT CLI. Operator collectively confirmed latest services, management access and stage22 reopening.

**Recovery:** Packet Tracer9.0.1.0858 crashed opening20/21. Preference reset, reinstall/restart did not establish the cause. The operator identified checkpoint19 as working. Offline comparison showed identical shared IOS configurations (running and startup), logical cabling and inspected server-service settings between19 and21. Working from a byte-identical19 copy avoids rebuilding those settings. No specific faulty device/object and no simulator fix are claimed;19/21 differ in extra test objects and other saved state.

**Decision:** Do not copy objects from the failing save into the recovered base. Defer the rogue-DHCP experiment rather than turn a request-failed symptom into a PASS. Reduce repeated checks and batch the remaining work.

**Current task:** Stage23 local AAA pilot, named SSH-LOCAL login and EXEC authorization on HQ edge VTY0–4, existing account/SSH source restriction retained, guarded by an open local console and rollback. This is not centralized AAA/accounting. No application/test results have been received yet.

**Next:** Receive pilot results and final PKT path; inspect the actual final save and distinguish runtime results from operator reports; reconcile remaining scope limitations before any final acceptance claim. Lab B remains separate.

**Evidence:** [New notes and excerpts](../evidence/lab-a-2026-11-14/README.md), [matrix](03-test-plan.md), [AAA procedure](../configs/packet-tracer/aaa-pilot/README.md).


### 2026-11-15 — Stage23 / AAA rollback and baseline closure

**Goal:** Finish the current configuration baseline safely, retain the final artifact privately and reconcile what actually passed.

**Pilot result:** The operator supplied two fresh SSH sessions at privilege1 instead of15. Global SSH-LOCAL authentication/EXEC-authorization lists existed, but the submitted VTY section did not include EXEC authorization binding. No parser error was supplied, so the cause is not established as a Packet Tracer limitation. The pilot is NOT accepted.

**Rollback and correction:** Restored no active AAA, login local, SSH-only and SSH-MGMT. The operator reported SSH works. Offline inspection of the first23 save found an extra login under the HQ console without a line password. The operator removed that residue and saved again, restoring the exact original console state. The historical rollback procedure now explicitly restores that prior state for this guarded lab case.

**Final artifact:** LabA_23_final_baseline.pkt;112414bytes;version9.0.1.0858;SHA2569744a0267c9d487f0ea9a15dc6cd73695af50671aedd60ab8dcc52fe967bdc3d. Eight IOS running/startup configurations match each other and working19; all15 logical links retained. A private archive was integrity-checked. No source file was edited by automation and no raw binary/credential-bearing export is published.

**Acceptance boundary:** Current baseline configuration work is closed, not the entire approved security scope. Fresh post-rollback privilege15 and independent final23 reopening evidence are absent. Rogue DHCP remains deferred; broader attacks, IoT/Branch management/portal alias and other gaps remain visible.

**Next:** Keep the current baseline stable, discuss the next project question, then refresh the separate Lab B host resource/isolation inventory before authorized deployment. Do not reconnect Lab A to Lab B.

**Evidence:** [Closure report](07-lab-a-baseline-closure-2026-11-15.md), [final evidence](../evidence/lab-a-2026-11-15/README.md), [test matrix](03-test-plan.md).

