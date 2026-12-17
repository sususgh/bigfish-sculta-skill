# 大肥鱼（BigFish）— AI 3D 创作技能包

**大肥鱼是一个面向 AI 宿主的开源 3D 创作与自动化 Skill。** 仓库：bigfish-sculta-skill。

## 项目路线：两条工作流，一个大脑

大肥鱼不重复开发上游 3D 引擎已经具备的能力。我们负责把工具连接起来，让 AI 能理解任务、选择后端、安排步骤、控制执行、验证结果并交付资产。

### 路线 A：Sculta 正式核心几何引擎

[Sculta](https://github.com/wrong-nebula/sculta) 是路线 A 的正式核心引擎。大肥鱼通过真实的 Sculta CLI 和 MCP 接口调用它，负责程序化几何建模、几何检查、预览与格式导出。

- CLI：执行 Sculta-Pipe、严格几何验证、lint、inspect、render、draw 和导出。
- MCP：连接 Sculta 上游提供的 eval、inspect、tx、export 四项工具。
- BigFish adapter：负责发现、版本探测、参数校验、工作区隔离、超时、错误处理、产物清单和来源记录。
- Sculta 不是神经网络 text-to-3D/image-to-3D 权重模型；不把它包装成它并不提供的能力。

### 路线 B：Blender Controller

保留 runtime/blender_controller，作为独立的本机 Blender 控制路线。它负责连接用户授权的 Blender 实例，执行受限操作并管理项目文件。后台 bpy 脚本和可见桌面 GUI 自动化必须分开报告；当前控制器原型不等于已经实现完整桌面控制。

### 共享的大肥鱼系统

- **Backend Registry**：统一登记 Sculta 与 Blender 的能力、版本、安装/健康状态、许可证和署名。
- **Task Router**：按任务能力和用户选择路由到路线 A 或路线 B。
- **Policy Gate**：用户授权、工作区边界、文件覆盖保护和取消策略。
- **Provenance**：区分上游软件、第三方贡献与 BigFish 原创适配代码。
- **Validation & Delivery**：核实文件是否真实生成、导出、可读取，并生成交付清单。

## 安装与使用

仓库地址：https://github.com/sususgh/bigfish-sculta-skill

运行 Sculta adapter 需要安装官方 Sculta CLI（原生二进制，或 Node.js 18+ 与 npm 包）；连接 MCP 时由宿主启动 sculta-mcp。大肥鱼不会未经同意安装软件或修改 AI 宿主配置。

Python 使用示例：从 pathlib 导入 Path，从 runtime.sculta_adapter 导入 ScultaAdapter 和 ScultaConfig；创建 ScultaAdapter(ScultaConfig(workspace=Path("./bigfish-workspace")))；调用 health_check()，再调用 evaluate("part = box(2, 2, 1) | bevel(0.08)", output="artifacts/part.glb", strict=True, render="artifacts/part.png")。

详见 runtime/sculta_adapter/README.md、runtime/orchestrator/README.md、docs/DUAL_3D_WORKFLOWS.md、docs/MODEL_REGISTRY_AND_ADAPTERS.md 和 docs/THIRD_PARTY_NOTICES.md。

## 版权与许可证

Sculta 上游项目由 wrong-nebula 与其贡献者维护，使用 GNU GPL-3.0。保留上游作者、贡献者、版权声明和完整许可证文本。BigFish 的适配器、注册中心、任务路由和协同代码是独立原创集成工作，按本仓库许可证及实际贡献记录标注。若以组合或分发方式交付 GPL 覆盖作品，必须履行 GPL 对应源代码、许可和声明义务；不得通过拆分目录来规避许可证要求。

BigFish 不声称拥有 Sculta、Blender 或其他第三方软件。具体分发边界需按实际组合方式进行许可证审查。

## 诚实的实现状态

代码已写入开发分支不代表已在用户电脑安装或完成 Windows/Linux/MCP 实机验证。交付报告必须分别标记：代码已提交、单元测试通过、CLI smoke test 通过、MCP tools/list 验证、Blender 实机验证。没有证据的项目不得标记为完成。
