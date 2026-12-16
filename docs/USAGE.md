# BigFish Skill — Installation and Usage

BigFish is a GitHub-downloadable Skill plus an executable multi-engine MCP runtime. It is not a DSH plugin package and is not installed with npm.

## Download

Repository: https://github.com/sususgh/bigfish-sculta-skill

ZIP: https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip

## Install on Windows 10/11

Requirements: Windows x64, Git for Windows, Rust stable (cargo), Python 3.10+, and network access to clone the engine repositories and download Rust dependencies.

From the extracted BigFish repository in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\runtime\install-windows.ps1 -InstallRoot D:\BigFish
```

The installer:
1. Clones Sculta, Hullyeah, BoneDry and Jolteon into D:\BigFish\engines.
2. Builds their native MCP/CLI binaries.
3. Installs the Skill to %USERPROFILE%\.dsh\skills\bigfish-sculta-skill\SKILL.md (or $DSH_HOME\skills\bigfish-sculta-skill\SKILL.md when DSH_HOME is set).
4. Generates a DSH MCP profile patch at D:\BigFish\skill\dsh-mcp.patch.yml.

It does not install GPU AI model weights.

## Verify

```powershell
.\runtime\verify-windows.ps1 -InstallRoot D:\BigFish
```

This checks expected native binaries and runs upstream goal-planner unit tests. Full acceptance still requires calling achieve for a real task and inspecting generated files and receipts.

## Connect to DSH

The upstream DeepSeek Harness skill filesystem provider documents these roots:
- Project: .dsh/skills and .agents/skills
- User: %DSH_HOME%\skills, defaulting to %USERPROFILE%\.dsh\skills
- Shared agent root: %USERPROFILE%\.agents\skills

The DSH model-facing skill catalog requires the first-party skill registry, filesystem provider and tool consumer:
- @deepseek-ai/dsh-skill
- @deepseek-ai/dsh-skill-filesystem
- @deepseek-ai/dsh-tool-skill

When those components are mounted, DSH discovers the BigFish SKILL.md from the user skill root and updates the catalog when the directory changes. Users can invoke it with /bigfish-sculta-skill or let the model load it from the catalog.

To expose the executable engines, merge the generated D:\BigFish\skill\dsh-mcp.patch.yml row into the active DSH profile's cordis.patch.yml. It configures @deepseek-ai/dsh-mcp-client with stdio transport and starts the BigFish achieve gateway. The installer deliberately does not edit the active DSH profile automatically.

The MCP server exposes one planner tool, achieve. Confirm DSH lists mcp__bigfish__achieve before asking it to create or process assets.

## Capability boundaries

- Sculta: procedural geometry, inspection and export.
- Hullyeah: mesh conditioning, UV/texture baking and collision assets.
- BoneDry: rigging and animation.
- Jolteon: lighting and rendering.
- TRELLIS.2 and Step1X-3D: optional AI image/text-to-3D backends; not installed by the current native runtime installer.
- Game-engine scene assembly and playable builds require a separate Godot/Unity/Unreal integration.

The runtime verification script checks executable presence and upstream planner tests. End-to-end acceptance still requires a real achieve request and inspection of the resulting files and receipts.

## API configuration

BigFish uses the LLM/API already configured in DSH. No API key is stored in this repository.
