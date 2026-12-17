# 大肥鱼（BigFish）— AI 3D 创作技能包

**大肥鱼是一个可从 GitHub 直接下载、安装的 AI 3D 创作 Skill 技能包。** 仓库名固定为 `bigfish-sculta-skill`，技能标识为 `bigfish-sculta-skill`。它不是 DSH 插件，也不是单独的 3D 软件。

## 项目定位

大肥鱼的目标是让 AI 通过自然语言完成完整的 3D 创作流程：

- **AI 生成 3D 模型**：文字/图片生成物体、角色、道具、建筑、场景和游戏资产。
- **AI 生成 3D 贴图与材质**：UV、PBR 材质，以及 Base Color、Normal、Roughness、Metallic、AO 等贴图工作流。
- **AI 生成 3D 动画**：角色骨骼、自动绑定、权重、动作设计、关键帧、动画片段和导出。
- **AI 生成 3D 场景与游戏资产**：模块化场景、碰撞体、LOD、灯光、相机和游戏引擎交付。
- **自然语言驱动**：用户在 DSH 普通聊天框描述想要的东西；AI 负责拆解任务、选择后端、调用工具、检查结果并汇报。

## 核心架构：Sculta + 开源项目能力补全

**Sculta 是本项目的核心几何/建模基础**，负责适合它的程序化几何构建、几何检查与导出。单靠 Sculta 并不能覆盖 AI 图生 3D、完整 PBR 贴图、角色自动绑定、复杂动画和可运行游戏。因此，大肥鱼采用模块化开源生态补全能力，而不是把所有功能错误地归到 Sculta 身上。

候选开源组件（按实际硬件、接口和许可证选择，不要求全部安装）：

| 能力 | 可集成项目 | 角色 |
|---|---|---|
| 程序化几何 | [Sculta](https://github.com/wrong-nebula/sculta) | 核心几何建模、检查与导出 |
| 图像/文本生成 3D | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2)、[Step1X-3D](https://github.com/stepfun-ai/Step1X-3D) | 生成网格与 3D 资产 |
| 贴图与 PBR 材质 | [SUPRA-Tex](https://github.com/Supra-3D/SUPRA-Tex)、[StableGen](https://github.com/sakalond/StableGen) | 纹理生成、材质增强与 Blender 工作流 |
| 角色、骨骼、动画 | [Blender](https://github.com/blender/blender) 及其开源插件/脚本生态 | 清理模型、自动/辅助绑定、动画制作与烘焙 |
| 游戏引擎 | [Godot](https://github.com/godotengine/godot) | 场景组装、物理、交互、游戏运行与导出 |

项目列表是可选集成方向，不代表这些引擎已全部安装或已经完成互操作测试。集成前必须核实代码、模型权重、数据集和插件各自的许可证、硬件要求、接口及可用性；不能仅凭“开源”二字就假定所有权重都允许任意商用。

## 从 GitHub 直接安装

Windows 10/11 可使用仓库内的 PowerShell 安装脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\\scripts\\install.ps1 -Scope User
```

安装目录、项目级安装和 DSH 实际识别验证请查看 [DSH 原生集成说明](docs/DSH_INTEGRATION.md)。本地文件检查命令见 `scripts/verify-install.ps1`。

仓库地址：

`https://github.com/sususgh/bigfish-sculta-skill`

直接下载 ZIP：

`https://github.com/sususgh/bigfish-sculta-skill/archive/refs/heads/main.zip`

也可以在 DSH 的技能目录中克隆仓库（先确认你的 DSH 版本实际使用的 skills 目录）：

```bash
git clone https://github.com/sususgh/bigfish-sculta-skill.git bigfish-sculta
```

安装后，技能目录中应直接包含 `SKILL.md`。刷新/重启 DSH 的技能加载器，并确认 `bigfish-sculta-skill` 已被识别。**不要使用 npm 安装或 `dsh plugin add`，这不是插件包。**

## 运行条件与诚实边界

技能包提供 AI 工作流、任务规划和工具选择能力；实际生成需要安装并连接相应开源后端。模型权重可能很大，首次下载前应显示体积、许可证和硬件需求并取得用户同意。

大肥鱼必须明确区分：计划、生成源文件、实际导出、验证通过、在目标软件中运行测试。没有执行的步骤不得谎称完成。

## 可执行运行时（开发中）

仓库新增了本地 BigFish MCP Runtime：可诊断后端、执行 Sculta CLI 几何测试、运行 Blender UV/PBR/骨架/动画导出测试，并探测可配置的 AI 3D/PBR 服务。安装说明见 [Runtime README](runtime/README.md)，Windows 构建脚本为 `scripts/install-runtime.ps1`。

注意：Runtime 代码目前仍处于开发分支，尚未在用户的 Windows 10 电脑或 DSH 会话中完成构建、安装和端到端验收；AI 3D 与 AI PBR 推理后端也尚未接通。

## 工程实施路线

大肥鱼的可执行运行时按阶段建设，包含 Sculta MCP、Blender、AI 3D 生成、PBR 纹理、Godot 游戏交付和端到端验收。当前完成状态与每阶段验收条件见 [实施路线图](docs/IMPLEMENTATION_ROADMAP.md)。

## 许可证

本仓库许可证仅覆盖本仓库原创内容。Sculta、TRELLIS.2、Step1X-3D、SUPRA-Tex、StableGen、Blender、Godot 及其模型权重均遵循各自许可证；集成时保留署名、版权声明和许可证要求。
