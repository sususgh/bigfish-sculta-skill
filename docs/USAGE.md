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

The correct destination directory and reload command depend on the host application. Confirm DSH's skill loader documentation or configuration before selecting a path. This repository does not currently prove a specific DSH skills directory.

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
