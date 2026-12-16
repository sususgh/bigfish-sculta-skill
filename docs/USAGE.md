# BigFish Skill — Installation and Usage

BigFish is a portable AI skill package. It is **not** a DSH plugin and must not be installed with `dsh plugin add`.

## Download from GitHub

Repository:
`https://github.com/sususgh/bigfish-sculta-skill`

Direct ZIP:
`https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip`

1. Download the ZIP from the direct link or use GitHub's **Code → Download ZIP**.
2. Extract it.
3. Locate `SKILL.md`.
4. Copy the skill folder into the AI host's documented skills directory.
5. Refresh/reload skills in that host.

### DSH default installation directory

DSH's default global skills directory is `~/.dsh/skills/` (Windows: `%USERPROFILE%\\.dsh\\skills\\`). Install BigFish as:

```text
<DSH_HOME>/skills/bigfish-sculta-skill/SKILL.md
```

On Windows PowerShell, this command downloads the current GitHub main-branch archive and installs the skill file:

```powershell
$ErrorActionPreference = 'Stop'
$dshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $HOME '.dsh' }
$skillDir = Join-Path $dshHome 'skills/bigfish-sculta'
$zip = Join-Path $env:TEMP 'bigfish-sculta-main.zip'
$extract = Join-Path $env:TEMP 'bigfish-sculta-main'
Invoke-WebRequest 'https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip' -OutFile $zip
if (Test-Path $extract) { Remove-Item $extract -Recurse -Force }
Expand-Archive $zip -DestinationPath $extract -Force
New-Item -ItemType Directory -Path $skillDir -Force | Out-Null
Copy-Item (Join-Path $extract 'bigfish-sculta-skill-main/SKILL.md') (Join-Path $skillDir 'SKILL.md') -Force
Remove-Item $zip -Force
Remove-Item $extract -Recurse -Force
Write-Host "BigFish installed to $skillDir"
```

After installation, reload DSH or start a new session. Confirm the skill appears in DSH's skill list. Do not use `dsh plugin add` for BigFish.

## Use it

After the host has loaded the skill, ask in normal chat:
- “用 BigFish 给我建一个低多边形奇幻村庄。”
- “制作一个可用于游戏的角色模型，并准备骨骼动画。”
- “创建一个 3D 平台游戏原型。”
- “检查这个模型的网格质量并导出 GLB。”

## Execution backends

- Sculta: procedural geometry, inspection, validation, supported exports.
- Blender or compatible rigging tools: skeletons, weights, animation.
- Godot, Unity, or Unreal: scene assembly, gameplay, physics, runtime testing, playable builds.

A skill provides instructions; it does not replace these execution tools. Report which steps actually ran.

## API configuration

BigFish uses the LLM/API already configured in the host application. No API key is stored in this repository.
