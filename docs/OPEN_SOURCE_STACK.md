# 大肥鱼开源技术栈与能力分工

大肥鱼以 Sculta 为核心几何基础，优先使用 Sculta 上游提供的跨引擎 Goal Planner 调度原生开源引擎。AI 图像/文本生成模型作为可选的生成前端，不与几何处理引擎混为一谈。

| 能力层 | 项目 | 主要职责 | 当前集成状态 |
|---|---|---|---|
| 核心几何 | [Sculta](https://github.com/wrong-nebula/sculta) | Sculta-Pipe 程序化几何、几何检查、GLB/STEP/3MF/STL/OBJ 等导出 | Windows 运行时安装器克隆并编译 MCP server；Goal Planner 原生支持 |
| 网格处理 / PBR 烘焙 | [Hullyeah](https://github.com/wrong-nebula/hullyeah) | 网格修复、减面、UV pack、Normal/Packed ORM/Albedo 烘焙、LOD、碰撞 hull | Windows 运行时安装器克隆并编译 MCP server；Goal Planner 原生支持 |
| 绑定与动画 | [BoneDry](https://github.com/wrong-nebula/bonedry) | Rigging、运动学、程序化动作、蒙皮、动画导出与 lint | Windows 运行时安装器克隆并编译 CLI/MCP 子命令；Goal Planner 原生支持 |
| 灯光与渲染 | [Jolteon](https://github.com/wrong-nebula/jolteon) | CPU/GPU 渲染、PBR 灯光、严格画面检查 | Windows 运行时安装器克隆并编译 MCP server；Goal Planner 原生支持 |
| 图像/文本到 3D | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2)、[Step1X-3D](https://github.com/stepfun-ai/Step1X-3D) | 深度生成式 3D 模型 | 候选后端；尚未由当前安装器部署或接入 |
| 生成式贴图 | [SUPRA-Tex](https://github.com/Supra-3D/SUPRA-Tex)、[StableGen](https://github.com/sakalond/StableGen) | 语义/图像驱动纹理生成与 Blender/ComfyUI 工作流 | 候选后端；尚未由当前安装器部署或接入 |
| DCC 后备 | [Blender](https://github.com/blender/blender) | 手工修型、特定插件、复杂 DCC 编辑与格式桥接 | 可选；不是当前原生 Goal Planner 的必需组件 |
| 游戏运行时 | [Godot](https://github.com/godotengine/godot) | 场景、物理、玩法逻辑、运行测试与导出 | 可选；尚未接入 BigFish 游戏工程构建链 |

## 设计原则

1. Sculta 是核心几何模块，不是全部能力的唯一来源。
2. Sculta 上游的 Goal Planner 是当前多引擎调度入口；BigFish 通过 MCP 的 achieve 工具提交具名目标，由 Planner 自动安排依赖。
3. Hullyeah 的贴图烘焙能力与 TRELLIS/SUPRA-Tex 这类生成式模型严格区分；不得将普通烘焙称为 AI 生成纹理。
4. AI 图像/文本到 3D 模型权重可能很大且有独立许可，部署前必须核对硬件、权重许可和磁盘空间。
5. 优先调用已安装的本地工具；模型权重按需下载，下载前告知大小、许可证和硬件要求。
6. 分开核查源代码、模型权重、训练数据、插件和生成输出的许可条件。
7. 以真实工具调用和产物验证作为完成依据，不把工作流说明等同于已实现功能。
