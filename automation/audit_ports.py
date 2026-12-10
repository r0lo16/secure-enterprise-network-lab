"""Check the stage 15 IOS deltas against the lab's fixed port map."""
import argparse
import re
from pathlib import Path

STAGE = Path("configs/packet-tracer/hardening-15-18/15_ssh_i_nieuzywane_porty")
# Connected physical ports in the reference topology. All others must be parked.
USED = {
    "BR-SW-ACC-01": {"Fa0/1", "Fa0/2"},
    "HQ-SW-ACC-01": {"Fa0/2", "Fa0/3", "Fa0/4", "Fa0/5", "Gi0/1", "Gi0/2"},
    "HQ-SW-ACC-02": {"Fa0/1", "Fa0/2"},
    "HQ-SW-CORE-01": {"Fa0/1", "Fa0/2", "Fa0/23", "Fa0/24", "Gi0/1"},
    "HQ-SW-CORE-02": {"Fa0/1", "Fa0/2", "Fa0/23", "Fa0/24"},
}
PORTS = {f"Fa0/{n}" for n in range(1, 25)} | {"Gi0/1", "Gi0/2"}
HEADER = re.compile(r"interface (?:range )?(FastEthernet|GigabitEthernet)0/(\d+)(?:\s*-\s*(\d+))?", re.I)


def audit(path, used):
    state = {}
    selected = []
    errors = []
    for line_no, raw in enumerate(path.read_text().splitlines(), 1):
        command = " ".join(raw.lower().split())
        if command.startswith("interface "):
            match = HEADER.fullmatch(command)
            if not match:
                raise ValueError(f"line {line_no}: unsupported interface declaration")
            family, first, last = match.groups()
            prefix = "Fa" if family == "fastethernet" else "Gi"
            start, end = int(first), int(last or first)
            if not 1 <= start <= end <= (24 if prefix == "Fa" else 2):
                raise ValueError(f"line {line_no}: invalid port range")
            selected = [f"{prefix}0/{n}" for n in range(start, end + 1)]
        elif command in {"exit", "end"} or command.startswith(("line ", "vlan ", "ip access-list ")):
            selected = []
        elif selected:
            if command in {"shutdown", "no shutdown"}:
                key, value = "shutdown", command == "shutdown"
            elif command.startswith(("switchport mode ", "no switchport mode")):
                key, value = "access", command == "switchport mode access"
            elif command.startswith(("switchport access vlan ", "no switchport access vlan")):
                key, value = "vlan999", command == "switchport access vlan 999"
            elif command.startswith(("description ", "!")) or not command:
                continue
            else:
                raise ValueError(f"line {line_no}: unsupported interface command")
            for port in selected:
                state.setdefault(port, {})[key] = value
    for port in sorted(PORTS - used):
        missing = [k for k in ("shutdown", "access", "vlan999") if not state.get(port, {}).get(k)]
        if missing:
            errors.append(f"{port}: missing {', '.join(missing)}")
    for port in sorted(used):
        if any(state.get(port, {}).get(k) for k in ("shutdown", "vlan999")):
            errors.append(f"{port}: connected port disabled or assigned to VLAN 999")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=STAGE)
    directory = parser.parse_args().directory
    failed = False
    for extra in sorted({p.stem for p in directory.glob("*.txt")} - USED.keys()):
        print(f"FAIL {extra}: device missing from port map")
        failed = True
    for device, used in USED.items():
        try:
            errors = audit(directory / f"{device}.txt", used)
        except (ValueError, OSError) as exc:
            errors = [str(exc)]
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL {device}: {error}")
        else:
            print(f"PASS {device}: {len(PORTS - used)} parked, {len(used)} protected from parking")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
