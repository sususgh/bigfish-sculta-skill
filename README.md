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

## 可执行多引擎运行时

仓库现在提供 Windows 运行时安装器与 MCP 启动器，调用 Sculta 上游维护的跨引擎 Goal Planner：

- Sculta：核心程序化几何；
- Hullyeah：网格修复、UV/贴图烘焙和碰撞资产；
- BoneDry：骨骼、运动与动画；
- Jolteon：灯光和渲染。

安装脚本位于 `runtime/`，会克隆并编译上述四个上游项目，随后启动统一的 MCP `achieve` 调度入口。具体步骤见 [运行时安装说明](runtime/README.md)。

注意：这是真正的原生引擎调度层，但仍不等于所有 AI 生成功能已经齐备。TRELLIS.2 / Step1X-3D 等图像/文本到 3D 模型权重尚未由安装器部署；Godot 游戏运行时也尚未接入。我们已核对 DeepSeek Harness 上游文档：它支持 `SKILL.md` 目录技能、`%DSH_HOME%\\skills` 用户技能根，以及官方 `@deepseek-ai/dsh-mcp-client` stdio 配置。安装器会把技能放进 DSH 用户技能目录，并生成 MCP profile patch；仍需把 patch 合并进你正在使用的 DSH profile，之后才能完成宿主侧联通测试。

## 从 GitHub 直接安装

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

## 许可证

本仓库许可证仅覆盖本仓库原创内容。Sculta、TRELLIS.2、Step1X-3D、SUPRA-Tex、StableGen、Blender、Godot 及其模型权重均遵循各自许可证；集成时保留署名、版权声明和许可证要求。
