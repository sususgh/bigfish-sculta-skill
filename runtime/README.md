# BigFish executable runtime (Windows 10/11)

This runtime connects BigFish to the native cross-engine planner maintained in the Sculta repository. It is an executable MCP gateway, not just prompt text.

## Connected engines

| Engine | Role |
|---|---|
| Sculta | Core procedural geometry, inspection and export |
| Hullyeah | Mesh repair/conditioning, UV and baked maps, collision hulls |
| BoneDry | Rigging, motion, animation and animation export |
| Jolteon | Lighting, rendering and strict render checks |

The upstream planner's achieve tool plans named deliverables, resolves dependencies, dispatches native MCP calls and returns output receipts. BigFish invokes the upstream implementation instead of copying or claiming to reimplement it.

## Install on Windows

Requirements: Windows 10/11 x64, Git for Windows, Rust stable toolchain (rustup/cargo), Python 3.10+, network access to clone repositories and download Rust crates. Eight CPU cores and 16 GB RAM or more are recommended for compiling.

From the extracted BigFish repository in PowerShell:

    Set-ExecutionPolicy -Scope Process Bypass
    .\runtime\install-windows.ps1 -InstallRoot D:\BigFish

The installer clones the four upstream projects into D:\BigFish\engines, builds their MCP/CLI binaries, and installs SKILL.md into the DSH user skill root:
- %DSH_HOME%\skills\bigfish-sculta-skill when DSH_HOME is set;
- otherwise %USERPROFILE%\.dsh\skills\bigfish-sculta-skill.

It also generates D:\BigFish\skill\dsh-mcp.patch.yml. It does not silently install Git, Rust, Python, GPU drivers or large AI model weights. Existing engine directories are not updated or overwritten.

## Verify

    .\runtime\verify-windows.ps1 -InstallRoot D:\BigFish

This checks the expected binaries and runs upstream goal-planner unit tests. Full acceptance still requires calling achieve for a real task and inspecting generated files and receipts.

## Connect to DSH

The upstream DeepSeek Harness source documents local skill roots at project .dsh/skills and user %DSH_HOME%\skills (default %USERPROFILE%\.dsh\skills). The native skill loader uses directory bundles containing SKILL.md with YAML frontmatter. The required model-facing packages are:
- @deepseek-ai/dsh-skill
- @deepseek-ai/dsh-skill-filesystem
- @deepseek-ai/dsh-tool-skill

When those packages are mounted in the DSH composition, BigFish is discovered from the user skill root. DSH's skill filesystem provider watches the roots, so new skills and frontmatter changes appear in the next catalog without a restart.

The runtime installer also generates a Cordis profile patch that configures the official @deepseek-ai/dsh-mcp-client:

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
          - 'D:\BigFish\skill\start-bigfish.ps1'
        cwd: 'D:\BigFish\skill'
        startupTimeoutMs: 30000
        toolCallTimeoutMs: 60000

Merge the generated row from D:\BigFish\skill\dsh-mcp.patch.yml into the active DSH profile's cordis.patch.yml. The installer does not silently edit the user's active DSH profile. After reload, confirm DSH exposes mcp__bigfish__achieve.

## Boundaries

- This installs the Sculta/Hullyeah/BoneDry/Jolteon native production stack.
- It does not install TRELLIS.2, Step1X-3D or other GPU-heavy text/image-to-3D model weights. Those are optional AI-generation backends requiring separate hardware and license checks.
- It does not integrate Godot/Unity/Unreal game-runtime construction yet.
- It does not claim that a complete character animation or game has been generated until a real task has run and outputs have passed validation.
- Third-party code and model weights retain their own licenses.
