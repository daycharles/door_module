#!/usr/bin/env bash
# Simple installer script for Raspberry Pi OS (run on the Pi as a sudo-capable user)
set -euo pipefail

INSTALL_DIR=/home/poweralley/door_module
SERVICE_NAME=door_module.service
ENV_DIR=/etc/door_module
ENV_FILE=${ENV_DIR}/door_module.env

echo "Creating install directory ${INSTALL_DIR}"
sudo mkdir -p ${INSTALL_DIR}
sudo chown poweralley:poweralley ${INSTALL_DIR}

echo "Copying files"
sudo cp -r . ${INSTALL_DIR}/

echo "Creating Python venv and installing requirements"
sudo -u poweralley python3 -m venv ${INSTALL_DIR}/.venv
sudo -u poweralley ${INSTALL_DIR}/.venv/bin/pip install --upgrade pip
sudo -u poweralley ${INSTALL_DIR}/.venv/bin/pip install -r ${INSTALL_DIR}/requirements.txt

echo "Installing systemd service"
sudo mkdir -p ${ENV_DIR}
sudo cp ${INSTALL_DIR}/${SERVICE_NAME} /etc/systemd/system/${SERVICE_NAME}
# Copy example env file if present
if [ -f ${INSTALL_DIR}/door_module.env ]; then
  sudo cp ${INSTALL_DIR}/door_module.env ${ENV_FILE}
  sudo chown root:root ${ENV_FILE}
  sudo chmod 644 ${ENV_FILE}
fi

sudo systemctl daemon-reload
sudo systemctl enable ${SERVICE_NAME}
sudo systemctl restart ${SERVICE_NAME}

echo "Installation complete. Use 'sudo journalctl -u ${SERVICE_NAME} -f' to follow logs."