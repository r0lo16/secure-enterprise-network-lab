# Lab B — segmentation and HTTP marker, 2026-12-09

Source: operator-provided CT211/CT214 terminal output and OPNsense PF and Suricata EVE excerpts. All times below are UTC.

## LABB-09 — five TCP reachability checks

| Source | Destination | TCP source port | Expected | Observed |
| --- | --- | ---: | --- | --- |
| CT211 CLIENT, 10.77.10.10 | WWW 10.77.20.10:80 | 50955 | Allow | Connected |
| CT211 CLIENT, 10.77.10.10 | WWW 10.77.20.10:22 | 38455 | Block | Timed out; PF block,in on vtnet1 |
| CT211 CLIENT, 10.77.10.10 | Juice Shop 10.77.40.10:3000 | 37659 | Allow | Connected |
| CT211 CLIENT, 10.77.10.10 | DMZ 10.77.40.10:22 | 49297 | Block | Timed out; PF block,in on vtnet1 |
| CT214 DMZ, 10.77.40.10 | OPNsense management 10.77.99.1:443 | 37125 | Block | Timed out; PF block,in on vtnet3 |

Result: 5/5 matched policy. Each denied connection matched PF by protocol, source and destination IP and both ports. PF recorded three SYNs with the same sequence number per denied connection. Client start times were 15:08:06–15:08:13; the corresponding PF records were about seven seconds earlier on the firewall clock. These checks cover only the five listed paths.

## LABB-10 — HTTP User-Agent detection

CT211 sent two GET / requests to 10.77.40.10:3000 with Host shop.lab.test:3000.

| User-Agent | TCP source port | HTTP response | Local EVE evidence |
| --- | ---: | --- | --- |
| LABB-CONTROL | 56406 | 200 | No SID 9000212 entry for this connection in the supplied results |
| LABB-WEB-TEST | 56414 | 200 | SID 9000212, flow_id 230213003060503, 15:11:52.972698, vtnet1, action allowed |

Result: the local IDS detected the configured benign marker. The successful HTTP response and EVE record agree on the marked connection.

## Outstanding evidence

- LABB-08: two DNS rules provisioned and 25 NXDOMAIN responses observed on the dashboard. Historical Firing and recovery for both rules still need state-history evidence.
- Separate HTTP SID 9000210 event on Dec 9: flow_id 1736513551758098 was present in EVE and local syslog. The Loki query returned no matches at the time checked. Delivery of this particular event remains unconfirmed.
