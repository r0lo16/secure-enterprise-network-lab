# Security and Safety

This repository documents an intentionally vulnerable and defensive cybersecurity lab.

## Authorized scope

All attack simulation must remain inside the isolated Packet Tracer or Proxmox laboratory. Do not target public systems, production networks or devices without explicit authorization.

## Repository hygiene

Do not commit:

- Real passwords, API keys, private keys, tokens or cookies
- Production configuration backups
- Personal data or sensitive packet captures
- Public IP addresses or identifiers that reveal a real environment
- Unredacted screenshots containing secrets

Use placeholders such as `<REDACTED>` and keep local secrets outside version control.

## Responsible testing

- Define the target, source and expected traffic before every test.
- Verify isolation and snapshots/backups before destructive experiments.
- Keep Kali and vulnerable services off when not required.
- Stop a test immediately if traffic can escape the intended zone.
- Document limitations and residual risk honestly.
