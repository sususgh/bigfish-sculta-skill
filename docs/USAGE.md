# BigFish Skill — Installation and Usage

BigFish is a portable DSH-native Skill package. It is **not a standalone 3D engine** and the Skill itself does not bundle third-party engines or large model weights.

## Download

- Repository: https://github.com/sususgh/bigfish-sculta-skill
- ZIP archive: https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip
- First public release: https://github.com/sususgh/bigfish-sculta-skill/releases/tag/v1.0.0

## Install on DSH (Windows 10/11)

From a downloaded repository folder, open PowerShell and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Scope User
```

For a project-local install:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Scope Project -ProjectRoot "C:\path\to\your\project"
```

The installer downloads the repository ZIP, checks the Skill frontmatter, and installs the directory bundle.

Default user destination:
- If `DSH_HOME` is set: `$env:DSH_HOME\skills\bigfish-sculta-skill`
- Otherwise: `$HOME\.dsh\skills\bigfish-sculta-skill`

Project destination:
- `<projectRoot>\.dsh\skills\bigfish-sculta-skill`

The installer refuses to overwrite an existing installation unless `-Force` is supplied. When replacing, it first creates a timestamped backup.

**Important:** installing files is not the same as DSH recognizing the Skill. The DSH Profile must have the native Skill registry, filesystem provider, and Skill loader enabled. Follow [DSH_INTEGRATION.md](./DSH_INTEGRATION.md) to verify the actual catalog and body load.

## Verify the installation

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify-install.ps1 -Scope User
```

To additionally check the Sculta npm/WASM CLI (requires Node.js 18+ and may download the package into the npm cache):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\verify-install.ps1 -Scope User -CheckSculta
```

The local script does not claim that DSH has loaded the Skill. Confirm the Skill catalog and actual loader result inside a DSH session.

## Use it in ordinary DSH chat

After DSH has loaded the Skill, describe the task naturally:

- “用大肥鱼生成一个低多边形奇幻村庄。”
- “用图片生成一个可用于游戏的 3D 角色。”
- “给这个模型制作 PBR 贴图并检查 UV。”
- “给角色创建骨骼、权重和行走动画。”
- “创建一个 Godot 3D 游戏原型并运行测试。”

## Build the BigFish MCP Runtime (Windows)

From the repository root, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-runtime.ps1 -Workspace "D:\BigFish-Workspace"
```

The script installs the Node dependencies and compiles the MCP server. It prints a DSH MCP configuration entry; merge that entry into the existing DSH configuration rather than replacing other servers. Then add the separate Sculta MCP entry shown in [runtime/README.md](../runtime/README.md).

After DSH reloads its MCP configuration, call `bigfish_status`. Run `sculta_smoke_test` and `blender_pipeline_test` separately to verify actual output files. Do not mark AI 3D or AI PBR as connected based only on a health probe.

## Real execution backends

### Sculta — core geometry

Sculta upstream provides a CLI and a four-tool MCP server: `eval`, `inspect`, `tx`, and `export`. Its official setup guide documents a zero-install npm/WASM path:

```powershell
npx -y sculta-3d --version
```

The MCP server can be started with:

```powershell
npx -y -p sculta-3d sculta-mcp
```

A DSH MCP client connection must be configured before the model can call these tools. See the upstream [Sculta Agent Setup](https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md) and DSH's [MCP integration guidance](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/preset/agent-preset/skills/dsh-doc/references/mcp-bundle.md).

Sculta is the core geometry engine; it does not replace AI image-to-3D generation, a full PBR texturing system, Blender rigging/animation, or a game engine.

### Other backends

- AI text/image-to-3D: TRELLIS.2 or Step1X-3D, after checking hardware and model-weight licenses.
- Textures/PBR: SUPRA-Tex or StableGen/ComfyUI workflows, after compatibility checks.
- Mesh cleanup, UV, rigging, skin weights and animation: Blender.
- Scene, physics, gameplay, runtime and build: Godot.

These are candidate integrations until individually installed, connected, and tested. Do not download large model weights automatically.

## Execution status

BigFish reports each stage separately:

1. Planned
2. Installed
3. Connected
4. Generated
5. Exported
6. Validated
7. Runtime-tested

A successful Skill load does not prove that a 3D backend is installed. A successful backend connection does not prove that a model was generated. Only actual tool results and checked files count as completion.
