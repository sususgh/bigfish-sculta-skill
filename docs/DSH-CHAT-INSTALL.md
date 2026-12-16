# DSH Core Requirement: Chat-Based Skill Installation

## User experience

A user should be able to type in the DSH chat dialog:

> Install the BigFish 3D modeling and animation skill package.

DSH should:
1. Resolve the requested package against a trusted registry/catalog.
2. Show the exact package name, publisher, version, source, requested permissions, and install scripts/hooks.
3. Ask the user to confirm installation.
4. Invoke the DSH core plugin/package manager (not a tool supplied by the not-yet-installed package).
5. Install the package into the selected DSH profile.
6. Reload or refresh the plugin registry.
7. Verify that the package loaded and that `bigfish_sculta_skill_guide` is registered.
8. Report success only after verification, otherwise report the exact failure.

## Required core capability

Expose a built-in model-callable tool such as `dsh_install_plugin_package` from DSH core. It must exist independently of third-party plugins.

Suggested input:
- `package`: npm package name or trusted repository source;
- `profile`: target DSH profile;
- `version`: optional pinned version.

Required safeguards:
- allowlist or trusted registry policy;
- explicit user approval before installation;
- package name and version validation;
- dependency and lifecycle-script visibility;
- no shell interpolation of untrusted package names;
- installation in the selected profile only;
- rollback or clear recovery information on failure;
- post-install load verification;
- audit log of package, version, source, timestamp, and result.

The model must not be allowed to silently install arbitrary packages from chat without user approval.

## Why this is a DSH core feature

A plugin cannot register an install tool before it has itself been installed. Therefore BigFish can provide its skill instructions and modeling workflow after installation, but the initial “install this skill” chat action must be implemented by DSH core or another already-installed trusted package manager.

## BigFish package contract

- npm package: `@sususgh/bigfish-sculta-skill`
- DSH entrypoint: `dsh/index.js`
- registered tool: `bigfish_sculta_skill_guide`
- tool purpose: return the BigFish 3D modeling, animation pipeline, and game-production instructions to the active DSH model.

The BigFish skill uses the existing DSH LLM/API configuration. Actual modeling/animation/game execution still requires connected Sculta, animation, rendering, and game-engine backends.
