# Lab A evidence update — 2026-10-18

## Actual supplied text

- [Stage15 access switches](stage15-access-switches.txt): ACL counters, both VTY ranges and partial interface-status outputs. Some pasted prompts/backticks are operator artifacts; they are not commands to replay.
- [Stage16 clients and switches](stage16-dhcp-port-security.txt): three renewed leases and successful DNS/Internet pings, snooping bindings and Port Security counters.
- [CORE-01 Syslog output](core01-syslog-output.txt): actual pasted output, including historical down/up events; not a claim that every historical event describes current state.
- [Selected exact CORE NTP/routing lines](core-ntp-routing-excerpts.txt): source excerpts, explicitly selected, not fabricated full outputs.
- [Syslog screenshot observations](syslog-receipt-observations.md): all seven senders, with clear limits on what was published.

## Operator reports without complete per-test raw output

New Admin SSH allowed / Users denied; packet17 allowed HTTPS/Internet and blocked internal ping/Guest portal; fleet NTP stratum2 reported. Individual current NTP outputs for the five non-core devices, packet17 deny-counter deltas and approved portal.corp.lab alias/session remain to collect.

## Not claimed

Rogue DHCP/foreign MAC/BPDU Guard attack-retest, actual MAC flooding, final post-ACL failover, local/central AAA, fresh stage18 PKT inspection, accurate external time, trusted TLS identity, IPv6/anti-spoofing, Lab B deployment or CI.

[Status and remaining work](../../docs/05-lab-a-hardening-status.md) · [test matrix](../../docs/03-test-plan.md).
