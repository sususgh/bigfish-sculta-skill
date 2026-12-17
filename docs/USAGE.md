# BigFish Skill — Installation and Usage

BigFish is a portable AI skill package. It is **not** a DSH plugin, npm package, or standalone 3D engine.

## Download

Repository:
`https://github.com/sususgh/bigfish-sculta-skill`

ZIP archive:
`https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip`

1. Download the ZIP archive and extract it.
2. Keep the extracted folder containing `SKILL.md`.
3. Copy that folder into the skills directory documented by your AI host.
4. Reload the host's skills and confirm that `bigfish-sculta-skill` is listed.

> **DSH path note:** The skills directory can vary by DSH version and installation. This repository does not assume an unverified default path. Use the skills directory shown by your installed DSH version's documentation or settings.

## Windows PowerShell installation

Set `$skillsDir` to the actual skills directory used by your DSH installation, then run:

```powershell
$ErrorActionPreference = 'Stop'
$skillsDir = Read-Host 'Enter the full path to your DSH skills directory'
if ([string]::IsNullOrWhiteSpace($skillsDir)) { throw 'A skills directory is required.' }

$skillDir = Join-Path $skillsDir 'bigfish-sculta-skill'
$zip = Join-Path $env:TEMP 'bigfish-sculta-skill-main.zip'
$extract = Join-Path $env:TEMP 'bigfish-sculta-skill-main'

Invoke-WebRequest 'https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip' -OutFile $zip
if (Test-Path $extract) { Remove-Item $extract -Recurse -Force }
Expand-Archive $zip -DestinationPath $extract -Force
New-Item -ItemType Directory -Path $skillDir -Force | Out-Null
Copy-Item (Join-Path $extract 'bigfish-sculta-skill-main/*') $skillDir -Recurse -Force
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

- **Sculta:** core procedural geometry and supported geometry workflows.
- **AI 3D generation backends:** optional text/image-to-3D generation, selected after checking their requirements and licenses.
- **Blender and compatible tools:** mesh cleanup, UVs, materials, rigging, weights, animation, and export.
- **Godot, Unity, or Unreal:** scene assembly, gameplay, physics, runtime testing, and game builds.

The skill package does not bundle these backends. They must be separately installed and connected. A skill provides instructions and orchestration guidance; it does not by itself install or execute a 3D engine.

## API configuration

BigFish uses the LLM/API already configured in the host application. No API key is stored in this repository.

## Honest execution reporting

Always distinguish between planned, generated, exported, validated, and runtime-tested outputs. Never report an operation as complete unless it actually ran and its result was checked.
