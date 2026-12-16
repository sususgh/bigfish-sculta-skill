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

From the downloaded BigFish repository, run:

    Set-ExecutionPolicy -Scope Process Bypass
    .\runtime\install-windows.ps1 -InstallRoot D:\BigFish

The installer clones the upstream projects into D:\BigFish\engines, builds the four native MCP/CLI binaries and copies SKILL.md into D:\BigFish\skill. It does not silently install Git, Rust, Python, GPU drivers or large AI model weights. Existing engine directories are not updated or overwritten.

## Verify

    .\runtime\verify-windows.ps1 -InstallRoot D:\BigFish

This checks the expected binaries and runs upstream goal-planner unit tests. Full acceptance still requires calling achieve for a real task and inspecting generated files and receipts.

## Generic MCP configuration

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

The exact DSH core repository and its skill/MCP discovery contract have not yet been identified. This generic configuration is not claimed to be a verified DSH installation. Once that runtime is identified, implement and test its native loader/configuration rather than guessing a skills directory.

## Boundaries

- This installs the Sculta/Hullyeah/BoneDry/Jolteon native production stack.
- It does not install TRELLIS.2, Step1X-3D or other GPU-heavy text/image-to-3D model weights. Those are optional AI-generation backends requiring separate hardware and license checks.
- It does not claim that a complete character animation or game has been generated until a real task has run and outputs have passed validation.
- Third-party code and model weights retain their own licenses.
