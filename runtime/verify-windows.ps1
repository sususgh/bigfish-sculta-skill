[CmdletBinding()]
param([string]$InstallRoot = "D:\BigFish")
$ErrorActionPreference = "Stop"
$enginesRoot = Join-Path $InstallRoot "engines"
$checks = @(
    @{Name="Sculta MCP";Path="sculta\target\release\sculta-mcp.exe"},
    @{Name="Hullyeah MCP";Path="hullyeah\target\release\hullyeah-mcp.exe"},
    @{Name="BoneDry";Path="bonedry\target\release\bonedry.exe"},
    @{Name="Jolteon MCP";Path="jolteon\target\release\jolteon-mcp.exe"}
)
foreach ($check in $checks) {
    $exe = Join-Path $enginesRoot $check.Path
    if (-not (Test-Path $exe)) { throw "MISSING: $($check.Name): $exe" }
    Write-Host "PASS: $($check.Name) binary exists."
}
$planner = Join-Path $enginesRoot "sculta\examples\goal-planner"
Push-Location $planner
try {
    & python -m unittest discover -s . -v
    if ($LASTEXITCODE -ne 0) { throw "Upstream goal-planner unit tests failed." }
} finally { Pop-Location }
Write-Host "PASS: binary presence and upstream planner tests."
Write-Host "This does not prove a GPU text/image-to-3D backend is installed."
