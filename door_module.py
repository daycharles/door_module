#!/usr/bin/env python3
"""Door module for Raspberry Pi: reads RFID and reports to main UI listener.

Usage examples:
  python3 door_module.py --host 192.168.1.100 --port 5006 --door-id front-door
  python3 door_module.py --mock --door-id test-door

The script attempts to connect to the given host:port and send a JSON payload
for each tag read. If `--mock` is supplied it simulates tag reads (useful on a
dev machine without an MFRC522 reader).
"""
import argparse
import json
import socket
import time
import sys
import os

try:
    from mfrc522 import SimpleMFRC522
    import RPi.GPIO as GPIO
    HAS_HARDWARE = True
except Exception:
    HAS_HARDWARE = False


def send_payload(host, port, payload, timeout=5):
    data = json.dumps(payload).encode('utf-8')
    for attempt in range(1, 4):
        try:
            with socket.create_connection((host, port), timeout=timeout) as s:
                s.sendall(data)
                # try to read a short response (optional)
                try:
                    s.settimeout(2.0)
                    resp = s.recv(4096)
                    if resp:
                        try:
                            return json.loads(resp.decode('utf-8'))
                        except Exception:
                            return resp.decode('utf-8', errors='replace')
                except socket.timeout:
                    print(f"[door_module] No response from {host}:{port}")
                print(f"[door_module] Sent payload to {host}:{port}: {payload}")
                return None
        except Exception as e:
            print(f"[door_module] Failed sending payload (attempt {attempt}): {e}")
            time.sleep(0.5 * attempt)
    return None


def read_loop(host, port, door_id, mock=False, interval=0.5):
    if mock or not HAS_HARDWARE:
        print("[door_module] Running in mock mode (no hardware). Press Ctrl-C to exit.")
        counter = 1
        try:
            while True:
                payload = {
                    "door_id": door_id,
                    "uid": f"MOCK-{counter}",
                    "tag_text": f"MockTag{counter}",
                    "timestamp": time.time(),
                }
                resp = send_payload(host, port, payload)
                if resp is not None:
                    print(f"[door_module] Received reply: {resp}")
                counter += 1
                time.sleep(interval)
        except KeyboardInterrupt:
            print("[door_module] Exiting mock loop")
        return

    # Hardware mode
    reader = SimpleMFRC522()
    print("[door_module] MFRC522 reader initialized. Waiting for tags...")
    try:
        while True:
            try:
                uid, text = reader.read()
                payload = {
                    "door_id": door_id,
                    "uid": str(uid),
                    "tag_text": (text or "").strip(),
                    "timestamp": time.time(),
                }
                resp = send_payload(host, port, payload)
                if resp is not None:
                    print(f"[door_module] Received reply: {resp}")
                # Debounce: avoid immediate re-reads of same tag
                time.sleep(0.5)
            except OSError as e:
                print(f"[door_module] Reader error: {e}")
                time.sleep(1)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"[door_module] Unexpected error while reading tag: {e}")
                time.sleep(0.5)
    except KeyboardInterrupt:
        print("[door_module] Stopping on user request")
    finally:
        try:
            GPIO.cleanup()
        except Exception:
            pass


def parse_args():
    p = argparse.ArgumentParser(description="GateWise door module: RFID reader agent")
    p.add_argument("--host", default="127.0.0.1", help="Host/IP of GateWise listener")
    p.add_argument("--port", type=int, default=5006, help="Port of GateWise listener (TCP)")
    p.add_argument("--door-id", required=True, help="Unique door identifier (e.g., front-door)")
    p.add_argument("--mock", action="store_true", help="Run in mock mode (no hardware) for testing")
    return p.parse_args()


def main():
    args = parse_args()
    if args.mock and HAS_HARDWARE:
        print("[door_module] Warning: both hardware and --mock available; mock mode enabled by flag")

    if not args.mock and not HAS_HARDWARE:
        print("[door_module] Hardware libraries not available. Use --mock or install `mfrc522` on the Pi.")

    # Allow environment variables to override CLI values for seamless systemd usage
    host = os.getenv('DOOR_HOST', args.host)
    port = int(os.getenv('DOOR_PORT', args.port))
    door_id = os.getenv('DOOR_ID', args.door_id)

    read_loop(host, port, door_id, mock=args.mock)


if __name__ == '__main__':
    main()
