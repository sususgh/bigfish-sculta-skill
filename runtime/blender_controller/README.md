# BigFish Blender Controller MVP

Copyright (c) 2026 sususgh — BigFish integration code. Blender and its APIs remain the property of their respective rights holders and are distributed under Blender's own license.

This first runnable milestone provides an authenticated **localhost-only** bridge to a Blender session. It supports health check, scene inspection, adding a primitive, renaming the active object and saving a new copy of a project. It does not yet provide unrestricted mouse/keyboard control or autonomous character rigging.

## Requirements

- Blender 3.6 or newer (tested compatibility still needs to be verified against each target release).
- Python 3.9+ for the CLI client. No third-party Python packages are required by the client.
- The add-on runs inside Blender's bundled Python.

## Install the add-on

1. Download this repository or copy the `runtime/blender_controller` folder to a local directory.
2. In Blender, open **Edit → Preferences → Add-ons → Install from Disk** (wording varies by Blender version).
3. Select `runtime/blender_controller/__init__.py`, install it and enable **BigFish Local Controller**.
4. Open the add-on preferences. Set a long random Bearer token (at least 32 random characters). Keep it private.
5. Click **Start BigFish Local Bridge**. It binds only to `127.0.0.1`; do not change this to `0.0.0.0` or expose the port.

## Use the CLI

From a terminal, set the token copied from the add-on preferences.

PowerShell:
```powershell
$env:BIGFISH_BLENDER_TOKEN = "PASTE_YOUR_PRIVATE_TOKEN"
python .\runtime\blender_controller\client.py health
python .\runtime\blender_controller\client.py inspect
python .\runtime\blender_controller\client.py add --kind CUBE --name BigFish_TestCube
python .\runtime\blender_controller\client.py save-copy "$env:USERPROFILE\Documents\BigFish_Test.blend"
```

Linux/macOS:
```bash
export BIGFISH_BLENDER_TOKEN='PASTE_YOUR_PRIVATE_TOKEN'
python3 runtime/blender_controller/client.py health
python3 runtime/blender_controller/client.py inspect
python3 runtime/blender_controller/client.py add --kind UV_SPHERE --name BigFish_TestSphere
python3 runtime/blender_controller/client.py save-copy "$HOME/BigFish_Test.blend"
```

The save-copy operation refuses to overwrite an existing file. Stop the bridge from add-on preferences when finished.

## Security model

- HTTP server binds exclusively to loopback (127.0.0.1).
- Mutating commands require a Bearer token.
- Only a small allowlist of structured operations is accepted; no arbitrary Python or shell execution endpoint exists.
- Requests are size-limited and operations are dispatched to Blender's main thread.
- Do not share the token, expose the port, or install untrusted add-ons.
- This is a local user-authorized controller, not a remote access service.

## Next milestones

1. Add material and modifier operations with explicit validation.
2. Add mesh edit and UV operations.
3. Add rig/animation workflows.
4. Add UI observation and permission-scoped desktop interaction.
5. Add automated Blender-version matrix tests and end-to-end tests on Windows/Linux.

## Current status

Code has been committed to a development branch. Until run inside an actual Blender installation on target Windows/Linux machines, report it as an implementation prototype, not as verified production-ready software.
