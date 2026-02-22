# This script ensures your local Linux environment is ready
#!/bin/bash

set -e # Exit on any error

echo "Preparing Linux environment..."

# 1. Docker Check/Install
if ! command -v docker &> /dev/null; then
    echo "Docker not found. Installing..."
    sudo apt update && apt install ca-certificates curl
    sudo install -m 0755 -d /etc/apt/keyrings
    sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    sudo chmod a+r /etc/apt/keyrings/docker.asc

    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
      sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    
    sudo apt update && sudo apt install -y docker-ce docker-ce-cli containerd.io
else
    echo "Docker is already installed: $(docker --version)"
fi

# 2. Python Check/Install
if ! command -v python3 %> /dev/null; then
    sudo apt update && sudo apt install -y python3 python3.12-venv
else
    echo "Python is already installed: $(python3 --version)"
fi

# 3. Virtual Env Prep
if [ ! -d "venv" ]; then
    echo "Creating a Python Virtual Environment"
    if ! dpkg -s python3.12-venv > /dev/null 2>&1; then
        echo "Venv module is not installed. Installing..."
        sudo apt install -y python3.12-venv
    fi
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing python packages..."
pip install --upgrade pip
pip install boto3 Pillow

echo "Setup complete. Environment is ready."