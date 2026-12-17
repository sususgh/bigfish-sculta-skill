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


## 两条独立的 3D 工作路线

大肥鱼明确提供两种不同能力：

1. **AI 生成 3D**：由可替换的文字/图片到 3D 模型后端直接生成网格和资产。
2. **AI 控制 Blender**：在用户授权的本机桌面会话中，连接已安装的 Blender，实际操作建模、材质、UV、骨骼、动画、保存和导出。后台 `bpy` 脚本执行与可见桌面 GUI 控制分别报告，不混为一谈。

两条路线共用模型注册中心、统一适配器契约、能力路由、硬件检测、许可证/署名记录、验证和交付系统。Sculta 作为可选的独立几何后端，不替代 Blender。

本次双路线架构与适配器设计见：
- [双路线架构](docs/DUAL_3D_WORKFLOWS.md)
- [模型注册中心与适配器契约](docs/MODEL_REGISTRY_AND_ADAPTERS.md)
- [第三方署名与许可证记录](docs/THIRD_PARTY_NOTICES.md)

**实现状态说明：** 本次提交建立架构与技能规范，不代表 Blender 本地桥接、桌面控制或任何 AI 模型权重已经实现、安装或通过实机测试。
