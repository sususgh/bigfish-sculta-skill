# BigFish 可执行运行时实施路线图

## 目标

将 BigFish 从纯 Skill 指令包升级为可安装、可被 DSH 识别、可调用真实工具、可调度多个开源 3D 后端的模块化 AI 3D 创作系统。

Skill 本身继续保持轻量；运行时和各引擎按需安装。禁止把“写入工作流说明”标记为“引擎集成完成”。

## 目标架构

```text
DSH 普通聊天
    │
    ▼
BigFish Skill（意图理解、任务拆分、后端选择、验收规则）
    │
    ▼
BigFish Runtime / Tool Gateway（统一任务 API、能力探测、队列、日志、产物清单）
    │
    ├── Sculta Adapter（核心几何、布尔、检查、GLB/OBJ/STL/STEP 等）
    ├── AI 3D Adapter（文字/图片到 3D；可替换模型后端）
    ├── Texture Adapter（UV、Base Color、Normal、Roughness、Metallic、AO）
    ├── Blender Adapter（网格整理、UV、PBR、绑定、权重、动画烘焙）
    └── Game Engine Adapter（Godot 优先；后续按需求扩展 Unity/Unreal）
    │
    ▼
Artifact Store（源文件、模型、贴图、动画、场景、日志、许可证清单）
    │
    ▼
验证器（格式/网格/贴图/骨骼/动画/场景/运行测试）
```

## 后端分工

| 模块 | 首选职责 | 当前状态 |
|---|---|---|
| Sculta | 核心几何建模、几何查询、严格检查、导出 | 上游已提供 CLI 与 MCP；尚未在用户机器安装/联通 |
| TRELLIS | 聊天文字直接到 3D | 已新增远程服务与 Runtime 工具；CI/真实推理待验收 |\n| TRELLIS.2 | 图片到 3D 与 PBR 网格纹理 | 已新增远程服务与 Runtime 工具；CI/真实推理待验收 |\n| Step1X-3D | 图像到 3D 与纹理生成 | 备选后端；需审查硬件、权重许可和接口 |
| SUPRA-Tex / StableGen | 纹理与 PBR 材质工作流 | 候选后端；需逐项部署验证 |
| Blender | UV、网格清理、绑定、权重、动画、烘焙和转换 | 尚未部署/联通 |
| Godot | 场景、物理、游戏逻辑、运行与导出 | 尚未部署/联通 |

## 当前工程实现（开发分支）
新增聊天文字到 3D 的直接生成路径（代码已提交，待 CI 与真实推理验收）：
- `backends/trellis-text-service/server.py`：基于 Microsoft TRELLIS 官方 `TrellisTextTo3DPipeline` 的文本条件生成服务。
- Runtime 新增 `ai3d_text_to_3d` 和 `text3d_backend_probe`，聊天提示词可直接生成 GLB。
- 默认使用 `microsoft/TRELLIS-text-base`，可配置 large/xlarge；权重下载默认关闭。
- 官方 TRELLIS 同时提供文本和图片条件模型，但上游明确建议优先图像条件模型以获得更好的细节与创造性；图片入口继续使用 TRELLIS.2，聊天入口支持直接文字生成。
- TRELLIS v1 官方说明 Linux + NVIDIA GPU，通用最低显存约 16 GiB；具体模型规格需单独验证。文字服务需要独立 GPU 主机，不能在当前 16 GB 系统内存的 Windows 电脑上直接推断可运行。

新增 AI 3D/PBR 远程推理适配（代码已提交，未部署）：
- `backends/trellis2-service/server.py`：基于 TRELLIS.2 官方 image-to-3D 与 mesh-texturing pipeline 的 FastAPI 服务。
- `ai3d_image_to_3d`：向 GPU 服务上传参考图，接收 GLB 并验证 glTF 二进制签名。
- `pbr_mesh_texturing`：向 GPU 服务上传 PLY/OBJ 网格和参考图，接收 PBR GLB。
- 需要独立 Linux/NVIDIA GPU 主机，至少 24 GiB VRAM；服务默认不下载模型权重，必须显式允许后才下载。
- TRELLIS.2 本身同时覆盖图像到 3D 与 PBR 属性生成/网格纹理，可先作为统一 AI 后端，避免第一阶段同时维护多个大型模型。


已新增 `runtime/` 本地 MCP 网关与 Windows 安装脚本：
- 后端状态发现和受限工作区产物列表；
- 调用官方 `sculta-3d` CLI 执行几何 smoke test，并验证 GLB 文件；
- 调用 Blender 后台模式执行 UV、Base Color/Roughness 贴图、单骨骼关键帧动画及 GLB 导出测试；
- AI 3D/PBR 健康端点探测（仅连通性，不代表模型推理）；
- Windows GitHub Actions：运行 TypeScript 构建和真实 Sculta CLI GLB smoke test。

**状态边界：** 代码已提交到 PR #2；Windows GitHub Actions 已通过运行时编译、npm 高危漏洞审计，并由 MCP 测试客户端调用 BigFish MCP 的 `sculta_smoke_test`，真实执行 Sculta CLI strict 几何生成并验证 GLB；早期 CLI 运行日志记录 GLB 1,452 bytes、WT=ok、NM=0。Windows MCP 调用作业已通过；Blender Linux 作业仍在执行。未在用户电脑执行，也未完成 DSH 实际聊天调用。AI 3D 与 AI PBR 推理后端仍未接通。

## 分阶段验收

### Phase 0 — Skill 安装与识别
- [x] 仓库中存在标准 `SKILL.md` 和必需 YAML frontmatter。
- [x] 查阅 DSH 官方 Skill Provider/Consumer 文档。
- [ ] Windows 用户级安装脚本在干净环境运行成功。
- [ ] 项目级安装脚本运行成功。
- [ ] DSH 实际 catalog 中出现 `bigfish-sculta-skill`。
- [ ] DSH Skill loader 成功加载完整正文。

### Phase 1 — Sculta 可执行后端
- [x] 编写官方 npm/WASM CLI smoke test 调用逻辑（CI 待通过）；\n- [x] 在 Windows CI 中确认实际 GLB 导出通过（Sculta CLI strict smoke test，GLB 1,452 bytes，WT=ok、NM=0）；\n- [ ] 在用户 Windows 10 环境执行并确认实际 GLB 导出通过。
- [ ] 启动 Sculta MCP server。
- [ ] DSH 中出现并可调用原生 Sculta MCP 的 `eval`、`inspect`、`tx`、`export`；\n- [x] Windows CI MCP 测试客户端成功调用 BigFish `sculta_smoke_test` 并得到 GLB 产物。
- [ ] 执行严格几何 smoke test。
- [ ] 生成非空 GLB、PNG 预览和 SVG 蓝图。
- [ ] 检查退出码、几何 lint、文件大小和产物可打开性。

### Phase 2 — Blender 生产后端
- [x] 编写 Blender 版本探测与后台测试逻辑（尚未运行）；\n- [ ] 在 Windows 环境执行 Blender 后台测试并核验 GLB/贴图/动画。
- [ ] 实现可复用的 Blender Python adapter。
- [ ] 验证导入 GLB、UV 展开、PBR 材质、导出 GLB。
- [ ] 验证骨架、权重、关键帧和动画烘焙。
- [ ] 验证导出文件可被重新导入并播放。

### Phase 3 — AI 生成后端
- [ ] 审查 TRELLIS.2、Step1X-3D 的代码与模型权重许可。
- [ ] 探测 GPU/VRAM、驱动、CUDA、磁盘和内存要求。
- [x] 选定 TRELLIS.2 作为首个统一图像到 3D/PBR 候选后端，并实现远程服务与 Runtime 适配器；\n- [ ] 在符合 24 GiB VRAM 的 Linux GPU 主机部署 TRELLIS.2 图片生成服务并完成真实推理。\n- [ ] 在符合 TRELLIS 官方要求的 Linux GPU 主机部署 TRELLIS 文本服务并完成真实提示词推理。
- [ ] 完成一张输入图到 3D 网格的真实推理测试。\n- [ ] 完成一条聊天文字提示词到 3D 网格的真实推理测试。
- [ ] 记录模型版本、参数、输入、耗时、输出和许可证。

### Phase 4 — PBR 纹理后端
- [x] 选定 TRELLIS.2 mesh-texturing pipeline 并实现远程 API 适配；\n- [ ] 在 GPU 主机部署并完成真实网格纹理推理。
- [ ] 完成 UV 与纹理生成。
- [ ] 生成并验证 Base Color、Normal、Roughness、Metallic 等通道。
- [ ] 在 Blender 中重新加载材质并检查接缝、UV 拉伸和通道正确性。

### Phase 5 — Godot 游戏交付
- [ ] 生成标准 Godot 项目模板。
- [ ] 导入模型、材质、动画和场景。
- [ ] 生成最小交互玩法。
- [ ] headless 导入、运行/导出并检查日志。
- [ ] 至少完成一个可启动的测试项目。

### Phase 6 — 一键安装与回归
- [ ] Windows 10 安装器和诊断命令。
- [ ] 后端健康检查、依赖版本锁定、日志和错误恢复。
- [ ] 离线/低显存降级路径。
- [ ] 完整端到端验收报告。

## 工程原则

1. **先打通最小闭环：** DSH → BigFish Skill → Sculta MCP → GLB 文件 → 几何检查。
2. **再接大模型：** 只有在 Sculta 和 Blender 基础链路稳定后才部署大模型权重。
3. **模块化：** 每个后端都有独立 adapter、能力探测、版本信息和健康检查。
4. **可替换：** 后端不满足硬件/许可要求时可以替换，不把 BigFish 锁死在单一模型上。
5. **可审计：** 保存输入、模型/工具版本、命令参数、日志、产物哈希和验证结果。
6. **许可证透明：** 分别记录代码、权重、插件和资产许可；Sculta 上游声明 GPL-3.0-or-later，不能误写为 MIT。
7. **不静默安装：** 大型模型权重和系统级依赖安装前显示大小、来源、许可和硬件要求，取得用户同意。
8. **真实状态：** 每个模块只能标记为 planned、installed、connected、smoke-tested、artifact-verified、runtime-tested 之一，不能跳级。

## 首个可交付里程碑

完成 DSH 能识别 BigFish、能调用 Sculta MCP，并且通过严格 smoke test 导出可打开的 GLB、PNG 和 SVG。该里程碑不依赖大型 AI 3D 权重，可先在轻量环境验证整条调用链。
