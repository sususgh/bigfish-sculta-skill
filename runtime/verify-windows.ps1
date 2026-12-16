[CmdletBinding()]
param([string]$InstallRoot = "D:\BigFish", [string]$DshHome = "")
$ErrorActionPreference = "Stop"
$enginesRoot = Join-Path $InstallRoot "engines"
if ([string]::IsNullOrWhiteSpace($DshHome)) {
    $DshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $HOME ".dsh" }
}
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
$skillFile = Join-Path $DshHome "skills\bigfish-sculta-skill\SKILL.md"
if (-not (Test-Path $skillFile)) { throw "DSH Skill file not found: $skillFile" }
Write-Host "PASS: DSH Skill installed at $skillFile"
$patchFile = Join-Path $InstallRoot "skill\dsh-mcp.patch.yml"
if (-not (Test-Path $patchFile)) { throw "DSH MCP profile patch missing: $patchFile" }
Write-Host "PASS: DSH MCP profile patch exists at $patchFile"
$binaryDirs = @("sculta","hullyeah","bonedry","jolteon") | ForEach-Object { Join-Path $enginesRoot ($_ + "\target\release") }
$env:STACK_REPOS = $enginesRoot
$env:PATH = (($binaryDirs -join ";") + ";" + $env:PATH)
$planner = Join-Path $enginesRoot "sculta\examples\goal-planner"
Push-Location $planner
try {
    & python -m unittest discover -s . -v
    if ($LASTEXITCODE -ne 0) { throw "Upstream goal-planner unit tests failed." }
} finally { Pop-Location }
Write-Host "PASS: binary presence, DSH Skill install, and native goal-planner end-to-end tests."
Write-Host "This does not prove a GPU text/image-to-3D backend is installed."
