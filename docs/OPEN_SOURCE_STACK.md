# 大肥鱼开源技术栈与能力分工

大肥鱼以 Sculta 为核心几何基础，通过可选开源项目扩展 AI 3D 生成、贴图、动画和游戏制作能力。此清单是集成候选，不代表所有依赖已经安装或验证。

| 子系统 | 项目 | 主要职责 | 集成前检查 |
|---|---|---|---|
| 核心几何 | [Sculta](https://github.com/wrong-nebula/sculta) | 程序化几何、建模检查和导出 | CLI/MCP、格式、版本、许可证 |
| AI 3D 生成 | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | 图像到 3D 资产 | 权重许可、显存、环境 |
| AI 3D 生成/纹理 | [Step1X-3D](https://github.com/stepfun-ai/Step1X-3D) | 几何和纹理生成 | 代码与权重许可、显存 |
| PBR 纹理 | [SUPRA-Tex](https://github.com/Supra-3D/SUPRA-Tex) | 图像对齐纹理、PBR 材质 | 推理代码/权重许可、依赖 |
| Blender 生成工作流 | [StableGen](https://github.com/sakalond/StableGen) | Blender/ComfyUI 纹理与生成流程 | GPL 许可、ComfyUI 接口 |
| 绑定与动画 | [Blender](https://github.com/blender/blender) | 骨骼、权重、动画、烘焙 | 版本、插件、自动化接口 |
| 游戏运行 | [Godot](https://github.com/godotengine/godot) | 场景、物理、逻辑、运行和导出 | 目标平台、项目模板、构建测试 |

## 设计原则

1. Sculta 是核心几何模块，不是全部能力的唯一来源。
2. 各子系统通过可替换适配器连接，避免将某个模型或项目锁死为唯一后端。
3. 优先调用已安装的本地工具；模型权重按需下载，下载前告知大小、许可证和硬件要求。
4. 分开核查源代码、模型权重、训练数据、插件和生成输出的许可条件。
5. 以真实工具调用和产物验证作为完成依据，不把工作流说明等同于已实现功能。
