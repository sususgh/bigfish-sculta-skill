[CmdletBinding()]
param(
    [string]$InstallRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$OutputRoot = (Join-Path $InstallRoot "outputs")
)
$ErrorActionPreference = "Stop"
$enginesRoot = Join-Path $InstallRoot "engines"
$gateway = Join-Path $enginesRoot "sculta\examples\goal-planner\gateway.py"
if (-not (Test-Path $gateway)) { throw "BigFish gateway not found. Run runtime\install-windows.ps1 first." }
$env:STACK_REPOS = $enginesRoot
New-Item -ItemType Directory -Force -Path $OutputRoot | Out-Null
& python $gateway --output $OutputRoot
exit $LASTEXITCODE
