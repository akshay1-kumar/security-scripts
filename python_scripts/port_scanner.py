#!/usr/bin/env python3
"""
port_scanner.py - Basic TCP port scanner
Reads target IPs from live_hosts.txt, scans ports 20-1024,
and logs open ports to scan_results.txt.
"""

import socket
import sys
from datetime import datetime

INPUT_FILE = "live_hosts.txt"
OUTPUT_FILE = "scan_results.txt"
PORT_START = 20
PORT_END = 1024
TIMEOUT = 0.5  # seconds per connection attempt


def load_targets(filename):
    """Read target IPs from file, one per line."""
    try:
        with open(filename, "r") as f:
            targets = [line.strip() for line in f if line.strip()]
        if not targets:
            print(f"[!] {filename} is empty. No targets to scan.")
        return targets
    except FileNotFoundError:
        print(f"[!] Error: {filename} not found. Run your ping sweep first.")
        sys.exit(1)
    except PermissionError:
        print(f"[!] Error: no permission to read {filename}.")
        sys.exit(1)


def scan_port(ip, port):
    """Attempt to connect to a single port. Return True if open."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT)
            result = s.connect_ex((ip, port))
            return result == 0
    except socket.gaierror:
        print(f"[!] Hostname could not be resolved: {ip}")
        return False
    except socket.error:
        return False


def scan_host(ip, results_file):
    """Scan a single host across the defined port range."""
    print(f"\n[+] Scanning {ip} (ports {PORT_START}-{PORT_END})...")
    open_ports = []

    try:
        # Quick reachability check before the full port sweep
        socket.setdefaulttimeout(1)
        socket.gethostbyname(ip)
    except socket.gaierror:
        print(f"[!] Could not resolve {ip}, skipping.")
        results_file.write(f"{ip}: UNREACHABLE (DNS resolution failed)\n")
        return

    for port in range(PORT_START, PORT_END + 1):
        try:
            if scan_port(ip, port):
                print(f"    [OPEN] {ip}:{port}")
                open_ports.append(port)
        except KeyboardInterrupt:
            print("\n[!] Scan interrupted by user.")
            sys.exit(0)
        except Exception as e:
            # Catch-all so one bad port doesn't kill the whole scan
            print(f"    [!] Error scanning {ip}:{port} - {e}")
            continue

    if open_ports:
        results_file.write(f"{ip}: {open_ports}\n")
    else:
        results_file.write(f"{ip}: No open ports found in range {PORT_START}-{PORT_END}\n")

    print(f"[+] Finished {ip}. Open ports: {open_ports if open_ports else 'None'}")


def main():
    targets = load_targets(INPUT_FILE)

    with open(OUTPUT_FILE, "w") as results_file:
        results_file.write(f"Port Scan Results - {datetime.now()}\n")
        results_file.write(f"Port range: {PORT_START}-{PORT_END}\n")
        results_file.write("-" * 50 + "\n")

        for ip in targets:
            scan_host(ip, results_file)

    print(f"\n[+] Scan complete. Results saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
