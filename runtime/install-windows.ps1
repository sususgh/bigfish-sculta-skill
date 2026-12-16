[CmdletBinding()]
param([string]$InstallRoot = "D:\BigFish", [string]$DshHome = "", [switch]$SkipBuild)
$ErrorActionPreference = "Stop"
$enginesRoot = Join-Path $InstallRoot "engines"
if ([string]::IsNullOrWhiteSpace($DshHome)) {
    $DshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $HOME ".dsh" }
}
function Require-Command([string]$Name, [string]$Hint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) { throw "$Name is required. $Hint" }
}
Require-Command "git" "Install Git for Windows, reopen PowerShell, and retry."
Require-Command "cargo" "Install Rust using https://rustup.rs, reopen PowerShell, and retry."
Require-Command "python" "Install Python 3.10+ and ensure python.exe is on PATH."
$pythonVersion = & python -c "import sys; print('%d.%d' % sys.version_info[:2])"
if ([version]$pythonVersion -lt [version]"3.10") { throw "Python 3.10+ required. Found $pythonVersion." }
New-Item -ItemType Directory -Force -Path $enginesRoot | Out-Null
$repos = @(
    @{ Name="sculta"; Url="https://github.com/wrong-nebula/sculta.git"; Binary="sculta-mcp" },
    @{ Name="hullyeah"; Url="https://github.com/wrong-nebula/hullyeah.git"; Binary="hullyeah-mcp" },
    @{ Name="bonedry"; Url="https://github.com/wrong-nebula/bonedry.git"; Binary="bonedry" },
    @{ Name="jolteon"; Url="https://github.com/wrong-nebula/jolteon.git"; Binary="jolteon-mcp" }
)
foreach ($repo in $repos) {
    $path = Join-Path $enginesRoot $repo.Name
    if (-not (Test-Path $path)) {
        Write-Host "Cloning $($repo.Name)..."
        & git clone --depth 1 $repo.Url $path
        if ($LASTEXITCODE -ne 0) { throw "Git clone failed for $($repo.Name)." }
    } else {
        $origin = (& git -C $path remote get-url origin 2>$null)
        if ($LASTEXITCODE -ne 0 -or $origin.Trim() -ne $repo.Url) {
            throw "$path exists but is not the expected upstream checkout. Move it or choose another InstallRoot."
        }
        Write-Host "Using existing checkout without modifying it: $path"
    }
    if (-not $SkipBuild) {
        Write-Host "Building $($repo.Binary)..."
        & cargo build --release --manifest-path (Join-Path $path "Cargo.toml") --bin $repo.Binary
        if ($LASTEXITCODE -ne 0) { throw "Cargo build failed for $($repo.Name)." }
        $exe = Join-Path $path ("target\release\" + $repo.Binary + ".exe")
        if (-not (Test-Path $exe)) { throw "Expected executable missing: $exe" }
    }
}
$skillRoot = Join-Path $InstallRoot "skill"
$dshSkillRoot = Join-Path $DshHome "skills\bigfish-sculta-skill"
New-Item -ItemType Directory -Force -Path $skillRoot,$dshSkillRoot | Out-Null
$repoRoot = Split-Path -Parent $PSScriptRoot
$startScript = Join-Path $skillRoot "start-bigfish.ps1"
Copy-Item (Join-Path $repoRoot "SKILL.md") (Join-Path $skillRoot "SKILL.md") -Force
Copy-Item (Join-Path $repoRoot "SKILL.md") (Join-Path $dshSkillRoot "SKILL.md") -Force
Copy-Item (Join-Path $PSScriptRoot "start-bigfish.ps1") $startScript -Force
Copy-Item (Join-Path $PSScriptRoot "start-bigfish.ps1") (Join-Path $dshSkillRoot "start-bigfish.ps1") -Force

# DSH uses the first-party dsh-mcp-client Cordis entry. This patch is a ready-to-merge
# profile fragment; it is not silently written into the user's active DSH profile.
$startYaml = $startScript.Replace("'","''")
$cwdYaml = $skillRoot.Replace("'","''")
$patch = @"
- id: mcp-bigfish
  name: '@deepseek-ai/dsh-mcp-client'
  config:
    serverName: bigfish
    transport: stdio
    command: powershell.exe
    args:
      - -NoProfile
      - -ExecutionPolicy
      - Bypass
      - -File
      - '$startYaml'
    cwd: '$cwdYaml'
    startupTimeoutMs: 30000
    toolCallTimeoutMs: 60000
"@
Set-Content -Path (Join-Path $skillRoot "dsh-mcp.patch.yml") -Value $patch -Encoding UTF8
Copy-Item (Join-Path $skillRoot "dsh-mcp.patch.yml") (Join-Path $dshSkillRoot "dsh-mcp.patch.yml") -Force

Write-Host "BigFish runtime installation stage completed."
Write-Host "Engines: $enginesRoot"
Write-Host "DSH Skill: $(Join-Path $dshSkillRoot 'SKILL.md')"
Write-Host "DSH MCP profile patch (merge into active profile): $(Join-Path $skillRoot 'dsh-mcp.patch.yml')"
Write-Host "MCP gateway launcher: $startScript"
Write-Host "GPU text/image-to-3D model weights are not installed by this script."
