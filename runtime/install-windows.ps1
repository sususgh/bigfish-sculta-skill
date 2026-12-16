[CmdletBinding()]
param([string]$InstallRoot = "D:\BigFish", [switch]$SkipBuild)
$ErrorActionPreference = "Stop"
$enginesRoot = Join-Path $InstallRoot "engines"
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
New-Item -ItemType Directory -Force -Path $skillRoot | Out-Null
$repoRoot = Split-Path -Parent $PSScriptRoot
Copy-Item (Join-Path $repoRoot "SKILL.md") (Join-Path $skillRoot "SKILL.md") -Force
Copy-Item (Join-Path $PSScriptRoot "start-bigfish.ps1") (Join-Path $skillRoot "start-bigfish.ps1") -Force
@{
    name="bigfish"
    command="powershell.exe"
    args=@("-NoProfile","-ExecutionPolicy","Bypass","-File",(Join-Path $skillRoot "start-bigfish.ps1"))
} | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 (Join-Path $skillRoot "mcp-server.json")
Write-Host "BigFish runtime install stage completed."
Write-Host "Engines: $enginesRoot"
Write-Host "Skill: $(Join-Path $skillRoot 'SKILL.md')"
Write-Host "MCP launch descriptor: $(Join-Path $skillRoot 'mcp-server.json')"
Write-Host "DSH-specific config is pending verification against the actual DSH core runtime."
Write-Host "GPU text/image-to-3D model weights are not installed by this script."
