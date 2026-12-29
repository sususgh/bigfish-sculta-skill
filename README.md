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
| 程序化几何 | [Sculta](https://github.com/sususgh/scultaT) | 核心几何建模、检查与导出 |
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


## Blender 真正控制能力（保留现有 Skill）

现有技能包继续使用，不需要卸载或替换。要让大肥鱼实际操作 Blender，还必须额外安装 Blender 端控制插件，并在 DSH 中注册本地 MCP 服务。

- Blender 控制插件：见 [blenderDA 控制桥接开发分支](https://github.com/sususgh/blenderDA/tree/feature/dsh-blender-control/scripts/addons/dsh_blender_bridge)。
- DSH MCP 服务源码：本仓库的 \`blender_mcp/\`。
- 配置和 Windows 安装/连接测试：见 [blender_mcp/README.md](blender_mcp/README.md)。

技能包本身不是远程桌面控制器，也不会因为安装后自动获得 Blender 权限。Blender 路线必须同时完成 Blender 端插件安装与启用、启动本地桥接服务、在 DSH 中注册本仓库的本地 MCP 服务，并通过健康检查。只有这些步骤全部成功后，大肥鱼才会获得实际的 Blender 操作工具。高级雕刻准备、拓扑清理、骨骼权重诊断/修复、基础动作、程序化材质、UV 打包和纹理烘焙属于桥接 0.3.0 开发能力；是否可用以当前安装版本实际暴露的工具为准，发布前必须通过目标 Blender 版本的两项 smoke tests。


## Sculta 独立建模后备引擎（无需 Blender）

新增用户自己的 Sculta 仓库作为第二建模后端：

- 源码仓库：[sususgh/scultaT](https://github.com/sususgh/scultaT)
- 接入和 Windows 配置：[Sculta fallback 安装与使用说明](sculta_fallback/README.md)
- 能力：参数化 CAD、布尔几何、齿轮/螺纹/管道/放样、网格检查、PNG 预览，以及 GLB、STEP、3MF、STL、OBJ、SVG 导出。

**后备规则：** Blender 和 Blender 控制桥接可用时，复杂场景、雕刻、角色和动画优先使用 Blender；如果 Blender 不存在或桥接断开，但 Sculta MCP 已连接，大肥鱼就直接根据用户描述生成 Sculta-Pipe 模型、严格检查并导出文件，不应只回复建模教程。

Sculta 是确定性几何引擎，不是 AI 模型。模型设计由大肥鱼完成，Sculta 执行几何构建。npm/WASM 方式需要 Node.js 18+；从用户自己的 Rust 源码构建则需要 Git 与 Rust/Cargo。它不提供 Blender 的有机雕刻、专业角色绑定和复杂动画能力。


## 安装前请先看：两种建模模式（重要）

大肥鱼是**一个 Skill 技能包、一个聊天入口、两个可选建模后端**。下载 Skill 不等于自动安装建模软件，也不等于已经授予电脑控制权限。请在安装配置时选择以下一种模式：

### 选项 1：电脑没有安装 Blender（Sculta 独立模式）

适合没有安装 3D 建模软件、希望直接通过聊天生成参数化模型的用户。

- 不需要安装 Blender，也不需要 BlenderDA 插件。
- 需要安装并运行 Sculta MCP 后端；推荐 Node.js 18+ 的 npm/WASM 方式（首次运行需要下载所需 npm 包），或使用 Git + Rust/Cargo 从源码构建。
- Sculta 由大肥鱼根据自然语言编写几何脚本，再由 Sculta 执行。它适合参数化 CAD、尺寸明确的零件、硬表面几何、布尔建模和支持格式的模型导出。
- Sculta 不是生成式 AI 模型；它不会单独完成照片理解、语义化有机雕刻、专业角色骨骼绑定或复杂动画。
- 仅当 Sculta MCP 工具成功连接并且导出文件实际生成、检查通过后，才能报告模型已生成。

### 选项 2：电脑已经安装 Blender（BlenderDA 控制模式）

适合希望大肥鱼直接操作 Blender 场景、模型、材质和可用工作流的用户。

必须额外准备并完成以下步骤：

1. 安装兼容版本的 Blender，并保持 Blender 正常启动。
2. 从 [blenderDA 控制桥接仓库](https://github.com/sususgh/blenderDA/tree/feature/dsh-blender-control/scripts/addons/dsh_blender_bridge) 安装 dsh_blender_bridge 插件，在 Blender 中启用它。
3. 在插件偏好设置中设置至少 24 个字符的随机访问令牌，并启动 DSH Bridge。桥接默认只监听本机 127.0.0.1:8765；不要把端口暴露到公网或局域网。
4. 安装本 Skill 仓库中的 blender_mcp/ 本地 MCP 服务，在 DSH 中注册为 stdio MCP 服务，并配置 DSH_BLENDER_URL 与 DSH_BLENDER_TOKEN。令牌必须保密，不要提交到 Git。
5. 在 DSH 中确认 blender_health、blender_available_actions 等工具真实出现且健康检查成功。仅仅安装 Blender 或看到插件文件夹，不代表大肥鱼已经能控制 Blender。

Blender 必须在控制期间保持运行。若插件未启用、桥接未启动、令牌不匹配或 MCP 未注册，控制功能就无法使用。具体支持的 Blender 版本以发布说明中的兼容性测试结果为准；未测试的版本不应宣称兼容。

### 自动检测与切换规则

- 安装选择决定默认后端；每次任务开始前还会再次检查后端连接和可用能力。
- 选择选项 1：默认使用 Sculta，即使电脑上另有 Blender，也不会擅自切换。
- 选择选项 2：只有 Blender 版本、插件、桥接和 MCP 工具检查全部通过，才使用 BlenderDA。
- 选项 2 检查失败时，大肥鱼会说明具体失败环节，并询问是否改用 Sculta；不会静默切换或假装已经操作成功。
- 两个后端都不可用时，会明确提示缺少的依赖，不会虚构模型、文件或测试结果。
- 两个后端都可用时，会根据任务选择：场景编辑、雕刻准备、角色工作流优先考虑 Blender；尺寸化 CAD、参数化零件和硬表面几何优先考虑 Sculta。

### 功能范围与当前限制（请勿误解）

| 功能 | 当前说明 |
|---|---|
| 通过聊天描述生成参数化/硬表面模型 | Sculta 后端连接后可执行；结果取决于几何脚本和引擎能力 |
| 通过聊天操控 Blender | 需完成上述插件 + 本地 MCP 配置并通过连接测试 |
| 单张照片直接生成完整 3D 模型 | 不是仅安装本 Skill 就能保证的功能；需要另行部署兼容的图像到 3D 模型后端 |
| 多角度照片生成 3D | 需要支持多视图重建/生成的独立模型；遮挡和背面仍可能需要推断或人工修整 |
| 自动语义雕刻人脸、头发、衣物褶皱 | 当前桥接不等同于神经网络语义雕刻 |
| 角色骨骼与动作 | 有基础/模板化工作流；不能直接等同于生产级自动绑定、动作捕捉 |
| PBR 材质、UV 与烘焙 | 依赖 Blender 对应工具实际可用；程序化节点/烘焙不等于 AI 自动生成高质量贴图 |
| 游戏完整制作与运行 | 还需要 Godot/Unity/Unreal 等游戏引擎及实际构建测试 |

**版本与测试状态：** 不要仅凭仓库中出现某项工具名称就认定它已在所有电脑上可用。每次发布都应列出实际测试的操作系统、Blender 版本、Sculta 运行方式、通过的 smoke tests 和尚未验证的功能。未在真实目标环境完成测试的项目必须标为“未验证”。

如遇到安装问题，请先提供操作系统、Blender 版本（若选择选项 2）、DSH 版本和报错日志；不要把访问令牌发到公开 issue 或聊天截图中。


## 建模前先学习：专业资料检索与精细化质量门禁

大肥鱼新增强制的“先研究、后建模”工作流，避免只用基础几何体拼出粗糙成品。对人物、纸尿裤/拉拉裤、服装、鞋帽、机械产品等结构明确的对象，必须先检索多视角参考、结构图、尺寸/比例、材料和细节资料，建立部件清单与参考板，再做灰模、多视角核对、精细建模和质量检查。

- **人物模型**：分析头部、面部、躯干、骨盆、四肢、手足、关节、拓扑和服装分层；先保证比例和大形，再补充面部、手部、头发、皮肤与服装细节。
- **纸尿裤/拉拉裤**：区分胶贴式与裤型结构；按资料检查亲肤面层、导流层、吸收芯体、防漏底层、立体防漏隔边、腿围弹性、腰围、侧翼/侧缝、裆部、包臀覆盖、压纹和接缝。穿着状态与展开状态分别验收；大码按实际尺寸比例重新放样，不能只等比放大。
- **资料治理**：优先使用官方资料、制造商结构图、论文、公开专利附图和有许可的开源资产；记录来源与许可。任务级检索不等于模型训练，只有核验过且许可合规的数据才可进入本地知识库。
- **质量门槛**：整体轮廓/比例、结构完整性、局部细节、材质纹理、拓扑几何、多视角一致性逐项检查；不合格就返工，不得把未检查的模型称为精细成品。

具体执行规则、人物与纸尿裤结构清单、知识库治理和评分标准见 [SKILL.md 第 15 节](SKILL.md)。
