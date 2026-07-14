#!/bin/bash
# ping_sweep.sh - Simple ping sweep across a /24 subnet
# Usage: ./ping_sweep.sh 192.168.1

output_file="live_hosts.txt"

# --- Input validation ---
if [ $# -ne 1 ]; then
    echo "Usage: $0 <subnet>  (e.g. 192.168.1)"
    exit 1
fi

subnet="$1"

# Validate subnet format: three dot-separated octets (0-255)
if ! [[ "$subnet" =~ ^([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})$ ]]; then
    echo "Error: '$subnet' is not a valid subnet prefix. Expected format: X.X.X (e.g. 192.168.1)"
    exit 1
fi

# Validate each octet is 0-255
for octet in "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]}" "${BASH_REMATCH[3]}"; do
    if (( octet < 0 || octet > 255 )); then
        echo "Error: octet '$octet' out of range (0-255)."
        exit 1
    fi
done

# --- Sweep ---
> "$output_file"  # clear/create output file
echo "Starting ping sweep on ${subnet}.1 - ${subnet}.254 ..."
echo "----------------------------------------------------"

for i in $(seq 1 254); do
    host="${subnet}.${i}"
    # -c 1: one packet, -W 1: 1 second timeout (Linux ping)
    if ping -c 1 -W 1 "$host" &> /dev/null; then
        echo "[+] $host is up"
        echo "$host" >> "$output_file"
    fi
done

echo "----------------------------------------------------"
echo "Sweep complete. Live hosts saved to $output_file"
echo "Total live hosts found: $(wc -l < "$output_file")"
