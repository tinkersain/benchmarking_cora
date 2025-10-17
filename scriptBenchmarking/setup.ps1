# Configuration
$REPO_URL = "https://github.com/SWE-bench/SWE-bench.git"
$REPO_DIR = "SWE-bench"
$VENV_DIR = ".venv"
$PYTHON_PATH = "$VENV_DIR/Scripts/python.exe"

# Clone the repository if it doesn't exist
if (-not (Test-Path $REPO_DIR)) {
    Write-Host "Cloning $REPO_URL ..."
    git clone $REPO_URL $REPO_DIR
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path $VENV_DIR)) {
    Write-Host "Creating virtual environment at $VENV_DIR"
    python -m venv $VENV_DIR
}

# Activate the virtual environment
$activateScript = Join-Path $VENV_DIR "Scripts/Activate.ps1"
if (-not (Test-Path $activateScript)) {
    Write-Host "Failed to find virtual environment activation script."
    Exit 1
}
. $activateScript
if (-not $env:VIRTUAL_ENV) {
    Write-Host "Failed to activate virtual environment."
    Exit 1
}

# Install required packages
Write-Host "Installing required packages..."
& $PYTHON_PATH -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install required packages."
    Exit 1
}

# Install the SWE Bench package in development mode
Write-Host "Installing SWE-Bench"
Push-Location $REPO_DIR
if ($LASTEXITCODE -ne 0) {
    Write-Host "Push-Location failed. Current dir: $PWD"
    Get-ChildItem
    Exit 1
}

& "../$PYTHON_PATH" -m pip install -e .
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install SWE-Bench."
    Pop-Location
    Exit 1
}
Pop-Location
Write-Host "SWE-Bench installed successfully."

Write-Host "Setup completed successfully!"