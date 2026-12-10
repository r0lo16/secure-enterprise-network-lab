# Secure Enterprise Network Lab — final report

**Status as of 2026-12-10:** The network baseline, selected security checks, and configuration audit are documented. The remaining acceptance checks are listed below.

## Architecture

Lab A models HQ and Branch in Cisco Packet Tracer. It uses VLANs, OSPF, HSRP and ACLs for routing, gateway redundancy and traffic policy. Lab B runs independently on Proxmox and uses OPNsense (VM 210) to separate CLIENT, SERVER, DMZ, SOC and management. Suricata inspects traffic and Alloy forwards logs to Loki for analysis in Grafana.

## Results and evidence

| Area | Verified result | Evidence |
| --- | --- | --- |
| Lab A baseline | Final Cisco baseline archived. Remaining requirements and the reverted AAA pilot are recorded separately. | [Lab A closure](07-lab-a-baseline-closure-2026-11-15.md) |
| Lab A automation | Python audited five stage-15 configuration files. It checked the parking policy for 111 unused ports and verified that the deltas did not disable or park 19 connected ports. GitHub Actions passed on main. | [CI run](https://github.com/r0lo16/secure-enterprise-network-lab/actions/runs/48557466440) |
| Mini SOC | PF, Suricata and dnsmasq logs reached Loki during the December 7 retest. All five main dashboard counters populated. | [Mini SOC retest](14-lab-b-mini-soc-dashboard-retest-2026-12-07.md) |
| LABB-08 | Two DNS alert rules were provisioned. The dashboard recorded 25 NXDOMAIN responses during a controlled test. The query burst rule was observed back in Normal. | [Outstanding evidence](15-lab-b-segmentation-and-http-marker-2026-12-09.md#outstanding-evidence) |
| LABB-09 | Five of five TCP reachability checks matched policy. Two connections succeeded and PF logged three expected denials. | [Segmentation evidence](15-lab-b-segmentation-and-http-marker-2026-12-09.md) |
| LABB-10 | Both HTTP requests returned 200. Local EVE matched SID 9000212 to the request with the test User-Agent. | [HTTP marker evidence](15-lab-b-segmentation-and-http-marker-2026-12-09.md#labb-10--http-user-agent-detection) |

## Backup and recovery

On December 10, six archives were copied to a workstation outside the Proxmox host: OPNsense VM 210 and LXC guests 211–215. The compressed archives total approximately 2.56 GiB. All six passed `zstd -t`. A restore rehearsal on an isolated network remains pending. Recovery planning must also account for the Proxmox host bridge configuration separately.

## Remaining acceptance checks

- Confirm historical Firing and recovery for both LABB-08 Grafana rules.
- Confirm delivery to Loki of the December 9 SID 9000210 event already found in local EVE and syslog.
- Rehearse restoring the backup archives and verify guest services and network isolation.
- Retain the Lab A gaps recorded in its closure report, including the deferred rogue DHCP scenario and broader failure coverage.

The results cover the documented traffic paths and benign IDS markers. They establish the observed firewall policy and detection behavior for those tests.
