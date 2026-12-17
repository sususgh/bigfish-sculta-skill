---
name: bigfish-sculta-skill
description: 大肥鱼 BigFish AI 3D 创作与自动化技能。路线 A 以 Sculta 为正式几何核心引擎，通过 CLI/MCP 调用；路线 B 保留 Blender Controller。两路线共用模型/后端注册中心、任务调度、权限策略、验证、交付与版权追踪。
---

# 大肥鱼（BigFish）

## 1. 总体原则

大肥鱼是 AI 调度和协同系统，不是重新实现 Sculta 或 Blender 的替代品。优先复用上游公开、稳定的能力；BigFish 原创工作集中在任务理解、能力注册、路由、适配、控制、安全、验证和多工具协作。

## 2. 双路线

### 路线 A — Sculta（正式核心引擎）

使用上游项目：https://github.com/wrong-nebula/sculta

Sculta 负责其已有的程序化几何能力。BigFish 通过：
- CLI：eval、lint、inspect、render、draw、spec 和文件导出；
- MCP：上游 sculta-mcp 的 eval、inspect、tx、export；
- Python adapter：可执行文件发现、版本/健康检查、输入参数校验、受限工作区、超时、错误传播、产物验证和 provenance。

Sculta 是几何建模引擎，不是神经网络图生 3D / 文生 3D 模型。不要重复实现其内核、布尔、倒角、shell、loft、sweep、mesh lint、渲染或格式导出。

### 路线 B — Blender Controller

保留 runtime/blender_controller。通过用户授权的本地认证桥接连接 Blender，执行已明确允许的场景检查、基础建模、重命名和另存为副本等操作。后台 bpy 执行与可见桌面 GUI 控制分别记录；未实现的 GUI 控制不能声称已具备。

## 3. 共用模型/后端注册中心与任务调度

统一登记：
- backend ID、路线、版本、来源仓库和 revision；
- capability、输入/输出格式、运行方式、安装状态和健康状态；
- CPU/RAM/GPU/VRAM/磁盘需求（未知则标记 unknown）；
- 上游代码许可证、权重许可证（无权重则为 null）、作者和贡献者署名；
- BigFish 自己的适配器版本、日志与产物记录。

调度器根据 capability、用户明确偏好、后端可用性和策略决定路线。几何任务默认优先 Sculta；Blender 工程编辑任务路由至 Blender Controller。不能把生成 GLB 与实际编辑 .blend 工程混为一谈。

## 4. 安全策略

- 所有 Sculta CLI 参数以 argv 传递，禁止 shell=True。
- Sculta-Pipe 从 stdin 传递，不把用户文本拼接为 shell 命令。
- 所有输入输出路径限制在用户配置的 BigFish workspace 内。
- MCP server 通过 stdio 运行，并使用 Sculta --root 限制文件访问范围。
- 设置超时；严格几何验证失败时如实返回错误，不自动降级到非严格模式。
- 安装软件、下载依赖、修改 MCP 配置、写入或覆盖用户文件前取得明确同意。
- Blender 只控制用户授权的本地实例；支持停止和审计。不得绕过操作系统安全提示。

## 5. 交付与状态

分别报告：代码已提交、依赖已安装、CLI 可用、MCP 工具已连接、资产已生成、文件已导出、文件已验证、Blender 实机已测试。不得把其中一个状态替代另一个。

## 6. 版权与署名

Sculta 上游作者和贡献者、GPL-3.0 许可证与版权声明必须保留。BigFish 独立编写的适配器、注册中心、调度器、控制器和协同逻辑必须单独标注 BigFish 版权及实际贡献者。组合分发时遵守 GPL-3.0 的完整义务，不将上游代码冒称原创，也不把 BigFish 原创贡献错误归给 Sculta。
