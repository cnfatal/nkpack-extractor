# Ensure the script stops on errors
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Check if PyInstaller is installed
if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "PyInstaller is not installed. Installing..."
    pip install pyinstaller
}

# Define the source file to be packaged
$sourceFile = "src/gui.py"

# Check if the source file exists
if (-not (Test-Path $sourceFile)) {
    Write-Error "Source file $sourceFile does not exist."
    exit 1
}

# Run PyInstaller to package the application
Write-Host "Packaging $sourceFile into an executable..."
pyinstaller -n "NKPack Extractor" --onefile --windowed $sourceFile

# Notify the user of the output location
$outputDir = "dist"
if (Test-Path $outputDir) {
    Write-Host "Packaging complete. The executable is located in the '$outputDir' directory."
} else {
    Write-Error "Packaging failed. Output directory '$outputDir' not found."
}