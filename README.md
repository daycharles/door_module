# GateWise Door Module

This folder contains a small door module agent for Raspberry Pi that reads an MFRC522 RFID tag and reports the read as a JSON payload to the GateWise main UI (or the developer `network_listener`).

Features

- Hardware mode: uses `mfrc522` and `RPi.GPIO` to read tags.
- Mock mode: `--mock` simulates tags for development on non-Pi machines.
- Sends JSON over TCP to a configurable host:port.

Installation (on Raspberry Pi OS)

1. Create a virtualenv and activate it (optional but recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Enable SPI in `raspi-config` (the MFRC522 uses SPI). Reboot if prompted.

Usage

Run against a local `network_listener` for testing:

```bash
python3 door_module.py --host 0.0.0.0 --port 5006 --door-id front-door --mock
```

On a real Pi with the reader attached:

```bash
python3 door_module.py --host 192.168.1.100 --port 5006 --door-id front-door
```

Running locally on the Pi (recommended)

The `door_module` is configured to talk to a listener on localhost by default. Prefer running the listener on the same Pi or on the local network. The service unit included in this repo sets `DOOR_HOST=127.0.0.1`.

Quick test using the bundled test listener

```bash
# in one terminal on the Pi (or dev machine):
python3 test_listener.py --host 127.0.0.1 --port 5006

# in another terminal run the module in mock mode:
python3 door_module.py --door-id front-door --mock
```

Systemd service (deploy on the Pi)

Copy the service file and enable it. The service uses environment variables so you can tweak host/port/door id without changing the file.

```bash
sudo cp door_module.service /etc/systemd/system/door_module.service
sudo systemctl daemon-reload
sudo systemctl enable door_module.service
sudo systemctl start door_module.service
sudo journalctl -u door_module.service -f
```

Automated install script

There is an `install_on_pi.sh` helper that performs a simple install on Raspberry Pi OS (creates a venv, installs requirements, copies the service and env file, and enables the service).

Run on the Pi from the repository root:

```bash
sudo bash install_on_pi.sh
```

Quick checklist (commands to run on the Pi)

```bash
# 1) Clone repo on the Pi and enter it
git clone <repo> /home/pi/door_module && cd /home/pi/door_module

# 2) (optional) Inspect/adjust /etc/door_module/door_module.env
sudo nano /etc/door_module/door_module.env

# 3) Run the installer (creates venv, installs packages, enables service)
sudo bash install_on_pi.sh

# 4) Watch logs
sudo journalctl -u door_module.service -f

# 5) For development/testing, run the local listener and module in mock mode
python3 test_listener.py --host 127.0.0.1 --port 5006
python3 door_module.py --door-id front-door --mock
```

Systemd service example

Copy `door_module.service` to `/etc/systemd/system/` and edit the `ExecStart` path and environment as needed, then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable door_module.service
sudo systemctl start door_module.service
sudo journalctl -u door_module.service -f
```

Notes

- Adjust `--host`/`--port` to point at the machine running the GateWise UI or the `network_listener`.
- If the `mfrc522` package fails to install, consult its documentation — you may need OS-level packages and SPI enabled.
