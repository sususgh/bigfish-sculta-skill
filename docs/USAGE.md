# BigFish Skill — Installation and Usage

BigFish is a GitHub-downloadable Skill plus an optional executable multi-engine MCP runtime. It is not a DSH plugin and must not be installed with npm or dsh plugin add.

## Download

Repository: https://github.com/sususgh/bigfish-sculta-skill

ZIP: https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip

## Install the executable Windows runtime

Requirements: Windows 10/11 x64, Git for Windows, Rust stable (cargo), Python 3.10+, and network access to clone the engine repositories and download Rust dependencies.

From the extracted repository in PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\runtime\install-windows.ps1 -InstallRoot D:\BigFish
```

This clones Sculta, Hullyeah, BoneDry and Jolteon into D:\BigFish\engines, builds their MCP/CLI binaries, and copies SKILL.md into D:\BigFish\skill. It does not install GPU AI model weights.

Verify the installation:

```powershell
.\runtime\verify-windows.ps1 -InstallRoot D:\BigFish
```

Start the MCP gateway manually:

```powershell
.\runtime\start-bigfish.ps1 -InstallRoot D:\BigFish
```

The gateway exposes the upstream cross-engine goal planner as an MCP tool named achieve. It can plan named outputs and dispatch calls to Sculta, Hullyeah, BoneDry and Jolteon.

## Connect to DSH

The exact DSH core repository and its skill/MCP loading contract are not yet confirmed. Do not assume a skills directory or claim DSH auto-discovery works until the actual DSH runtime is identified and tested.

Generic MCP launch configuration (for MCP-compatible hosts):

```json
{
  "mcpServers": {
    "bigfish": {
      "command": "powershell.exe",
      "args": [
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        "D:\\BigFish\\skill\\start-bigfish.ps1"
      ]
    }
  }
}
```

After connecting, verify the host lists the BigFish achieve tool and call achieve with a small Sculta geometry task. A Skill file being present is not proof that the MCP server is connected.

## Use it

In a host that has loaded the Skill and connected the MCP gateway, ask in normal chat:
- “用大肥鱼生成一个低多边形奇幻村庄模型。”
- “检查这个 GLB 网格，修复法线并生成 UV 和碰撞体。”
- “给这个角色准备骨骼和一段走路动画。”
- “为这个模型制作灯光并渲染预览。”

## Capability boundaries

- Sculta: procedural geometry, inspection and export.
- Hullyeah: mesh conditioning, UV/texture baking and collision assets.
- BoneDry: rigging and animation.
- Jolteon: lighting and rendering.
- TRELLIS.2 and Step1X-3D: optional AI image/text-to-3D backends; not installed by the current native runtime installer.
- Game-engine scene assembly and playable builds require a separate Godot/Unity/Unreal integration.

The runtime verification script checks executable presence and upstream planner tests. End-to-end acceptance still requires a real achieve request and inspection of the resulting files and receipts.

## API configuration

BigFish uses the LLM/API already configured in the host application. No API key is stored in this repository.
