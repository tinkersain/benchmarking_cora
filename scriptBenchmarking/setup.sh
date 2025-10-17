#!/bin/bash
# This script must be sourced, not executed
# Usage: source setup.sh

# Check if the script is being sourced
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    echo "Error: This script needs to be sourced, not executed."
    echo "Please run it as: source ${0}"
    exit 1
fi

# Configuration
REPO_URL="https://github.com/SWE-bench/SWE-bench.git"
REPO_DIR="SWE-bench"
VENV_DIR=".venv"
PYTHON_PATH="$VENV_DIR/bin/python"

# Clone the repository if it doesn't exist
if [ ! -d "$REPO_DIR" ]; then
    echo "Cloning $REPO_URL ..."
    git clone $REPO_URL $REPO_DIR
fi

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment at $VENV_DIR"
    python3.11 -m venv $VENV_DIR
fi

# Activate the virtual environment
ACTIVATE_SCRIPT="$VENV_DIR/bin/activate"
if [ ! -f "$ACTIVATE_SCRIPT" ]; then
    echo "Failed to find virtual environment activation script."
    exit 1
fi
source "$ACTIVATE_SCRIPT"
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Failed to activate virtual environment."
    exit 1
fi

# Install the SWE Bench package in development mode
echo "Installing SWE-Bench"
pushd "$REPO_DIR"
if [ $? -ne 0 ]; then
    echo "pushd failed. Current dir: $PWD"
    ls
fi

"../$PYTHON_PATH" -m pip install -e .
if [ $? -ne 0 ]; then
    echo "Failed to install SWE-Bench."
fi
popd
echo "SWE-Bench installed successfully."

echo "Setup completed successfully!"