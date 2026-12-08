import argparse
import csv
import json
import platform
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import List


@dataclass
class WifiNetwork:
    ssid: str
    signal: str
    security: str
    risk: str


def evaluate_risk(security: str) -> str:
    sec = (security or "").upper().strip()
    if not sec or sec in ("--", "NONE", "OPEN") or "WEP" in sec:
        return "HIGH (Open/WEP)"
    if "WPA3" in sec:
        return "LOW (WPA3)"
    if "WPA2" in sec:
        return "OK (WPA2)"
    if "WPA" in sec:
        return "MEDIUM (Legacy WPA)"
    return "UNKNOWN"


def scan_linux() -> List[WifiNetwork]:
    if not shutil.which("nmcli"):
        raise RuntimeError("Command 'nmcli' not found. Install NetworkManager or run with --demo.")

    result = subprocess.run(
        ["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list"],
        capture_output=True,
        text=True,
        check=True,
    )
    networks: List[WifiNetwork] = []
    seen = set()
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split(":")
        ssid = parts[0].strip() or "<Hidden SSID>"
        signal = f"{parts[1].strip()}%" if len(parts) > 1 and parts[1].strip() else "N/A"
        security = ":".join(parts[2:]).strip() if len(parts) > 2 else "OPEN"
        if not security or security == "--":
            security = "OPEN"
        key = (ssid, security)
        if key in seen:
            continue
        seen.add(key)
        networks.append(WifiNetwork(ssid=ssid, signal=signal, security=security, risk=evaluate_risk(security)))
    return networks


def scan_windows() -> List[WifiNetwork]:
    result = subprocess.run(
        ["netsh", "wlan", "show", "networks", "mode=bssid"],
        capture_output=True,
        text=True,
        check=True,
    )
    networks: List[WifiNetwork] = []
    current_ssid = None
    current_auth = "OPEN"
    current_signal = "N/A"

    for raw_line in result.stdout.splitlines():
        line = raw_line.strip()
        ssid_match = re.match(r"^SSID\s+\d+\s*:\s*(.*)$", line, re.IGNORECASE)
        if ssid_match:
            if current_ssid is not None:
                networks.append(
                    WifiNetwork(
                        ssid=current_ssid or "<Hidden SSID>",
                        signal=current_signal,
                        security=current_auth,
                        risk=evaluate_risk(current_auth),
                    )
                )
            current_ssid = ssid_match.group(1).strip()
            current_auth = "OPEN"
            current_signal = "N/A"
        elif re.match(r"^(Authentication|Autentica)", line, re.IGNORECASE) and ":" in line:
            current_auth = line.split(":", 1)[1].strip() or "OPEN"
        elif re.match(r"^(Signal|Sinal)", line, re.IGNORECASE) and ":" in line:
            current_signal = line.split(":", 1)[1].strip() or "N/A"

    if current_ssid is not None:
        networks.append(
            WifiNetwork(
                ssid=current_ssid or "<Hidden SSID>",
                signal=current_signal,
                security=current_auth,
                risk=evaluate_risk(current_auth),
            )
        )
    return networks


def demo_networks() -> List[WifiNetwork]:
    samples = [
        ("Corp-Secure-5G", "92%", "WPA3"),
        ("Office-WiFi", "78%", "WPA2"),
        ("Legacy-Router", "54%", "WPA"),
        ("Free-Public-WiFi", "65%", "OPEN"),
        ("Old-Printer-AP", "41%", "WEP"),
    ]
    return [WifiNetwork(ssid=s, signal=sig, security=sec, risk=evaluate_risk(sec)) for s, sig, sec in samples]


def scan_wifi(demo: bool = False) -> List[WifiNetwork]:
    if demo:
        return demo_networks()
    system = platform.system()
    if system == "Linux":
        return scan_linux()
    if system == "Windows":
        return scan_windows()
    raise RuntimeError(f"Unsupported OS: {system}. Use --demo to preview sample output.")


def print_table(networks: List[WifiNetwork]) -> None:
    if not networks:
        print("No Wi-Fi networks detected.")
        return

    headers = ("SSID", "SIGNAL", "SECURITY", "RISK")
    rows = [(n.ssid, n.signal, n.security, n.risk) for n in networks]
    widths = [max(len(h), max(len(r[i]) for r in rows)) for i, h in enumerate(headers)]

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"

    print(sep)
    print(fmt.format(*headers))
    print(sep)
    for row in rows:
        print(fmt.format(*row))
    print(sep)

    insecure_count = sum(1 for n in networks if n.risk.startswith(("HIGH", "MEDIUM")))
    print(f"Total detected: {len(networks)} | Insecure/Legacy flagged: {insecure_count}")


def export_json(networks: List[WifiNetwork], path: str) -> None:
    payload = {
        "scanned_at": datetime.now().isoformat(timespec="seconds"),
        "total": len(networks),
        "networks": [asdict(n) for n in networks],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"[+] JSON report saved to: {path}")


def export_csv(networks: List[WifiNetwork], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["ssid", "signal", "security", "risk"])
        writer.writeheader()
        for n in networks:
            writer.writerow(asdict(n))
    print(f"[+] CSV report saved to: {path}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Cross-platform Wi-Fi network detector and security auditor (Linux & Windows)."
    )
    parser.add_argument("--only-insecure", action="store_true", help="Show only HIGH/MEDIUM risk networks")
    parser.add_argument("--json", dest="json_path", help="Export scan results to a JSON file")
    parser.add_argument("--csv", dest="csv_path", help="Export scan results to a CSV file")
    parser.add_argument("--demo", action="store_true", help="Run with sample networks (no Wi-Fi adapter required)")
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        networks = scan_wifi(demo=args.demo)
    except Exception as exc:
        print(f"[!] Scan error: {exc}")
        return

    if args.only_insecure:
        networks = [n for n in networks if n.risk.startswith(("HIGH", "MEDIUM"))]

    print_table(networks)

    if args.json_path:
        export_json(networks, args.json_path)
    if args.csv_path:
        export_csv(networks, args.csv_path)


if __name__ == "__main__":
    main()
