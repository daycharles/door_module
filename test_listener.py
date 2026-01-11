#!/usr/bin/env python3
"""Minimal TCP JSON listener for testing door_module locally.

Listens on 127.0.0.1:5006 by default and echoes an acknowledgement JSON.
"""
import socket
import json
import argparse


def run(host='127.0.0.1', port=5006):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen(1)
        print(f"[test_listener] Listening on {host}:{port}")
        while True:
            conn, addr = s.accept()
            with conn:
                data = conn.recv(8192)
                if not data:
                    continue
                try:
                    payload = json.loads(data.decode('utf-8'))
                    print(f"[test_listener] Received from {addr}: {payload}")
                except Exception as e:
                    print(f"[test_listener] Failed to parse JSON: {e}; raw={data}")
                resp = {"status": "ok", "received": True}
                conn.sendall(json.dumps(resp).encode('utf-8'))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--host', default='127.0.0.1')
    p.add_argument('--port', type=int, default=5006)
    args = p.parse_args()
    run(args.host, args.port)
