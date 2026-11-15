# Evidence

Evidence is organized by test ID. Each folder should contain only sanitized material:

- Test description and timestamp
- Exact input or command
- Expected and actual result
- Relevant log excerpt or alert
- Screenshot or diagram
- Before/after comparison
- Conclusion and residual risk

Large packet captures, disk images and secrets must not be committed.


## Lab A update — 2026-10-18

[Supplied CLI and screenshot observations](lab-a-2026-10-18/README.md) distinguish actual excerpts from operator reports. Stage14 was inspected offline; stages15–18 are supported by subsequent operator evidence, not an independently inspected stage18 PKT. Controlled attack/retests remain pending. No raw PKT, full credential-bearing configuration, screenshot binary or private host inventory was uploaded in this update.

## Lab A update — 2026-11-14

[New evidence notes](lab-a-2026-11-14/README.md) cover Port Security/BPDU Guard observations, private19/21 recovery comparison, final CORE state and DHCP/PAT. CLI, image transcription, offline inspection and collective operator reports are distinguished. AAA is instructions-ready/results-pending; rogue DHCP is deferred. Raw PKT, full converter JSON/XML, passwords/hashes/keys, crash dumps and screenshot binaries are excluded.


## Final baseline closure — 2026-11-15

[Final evidence and sanitized artifact manifest](lab-a-2026-11-15/README.md) record the failed/reverted AAA pilot, the console-residue correction and the inspected final23 save. The update distinguishes actual CLI, operator reports and offline checks; it does not claim fresh privilege15/reopening runtime proof. Raw PKT, credential-bearing exports, ZIP archives and screenshot binaries remain private.

