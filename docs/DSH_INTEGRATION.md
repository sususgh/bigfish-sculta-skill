# DSH 原生 Skill 集成与识别验证

本文依据 DeepSeek Harness（DSH）官方 Skill 文档编写。Skill 是指令包，不是插件；它通过 DSH 的 Skill Provider 被发现，再由 Skill Consumer 提供给模型加载。

## 1. DSH 支持的技能目录

DSH 本地文件系统 Provider 按优先级扫描以下位置：

| 范围 | 目录 |
|---|---|
| 当前项目 | `<projectRoot>/.dsh/skills` |
| 当前项目兼容目录 | `<projectRoot>/.agents/skills` |
| 自定义目录 | `Config.customSkillDirs` |
| 用户级 DSH | `$DSH_HOME/skills` |
| 用户级 DSH 默认位置 | `~/.dsh/skills` |
| 用户级 Agent 兼容目录 | `~/.agents/skills` |

Windows 默认用户目录通常对应 `%USERPROFILE%\.dsh\skills`；如果设置了 `DSH_HOME`，应以该变量指定的位置为准。

## 2. BigFish 的目录结构

必须把 `SKILL.md` 放在技能目录的第一层，不能额外套一层子目录：

```text
skills/
└── bigfish-sculta-skill/
    ├── SKILL.md
    ├── README.md
    ├── docs/
    ├── scripts/
    └── runtime/
```

当前 DSH 文件系统 Provider 支持：
- `<skill-name>/SKILL.md` 目录包；
- 扫描根目录下的 `<skill-name>.md` 平铺文件。

它不会递归发现任意深度的 `**/SKILL.md`。因此上述目录结构是必要条件。

## 3. DSH 识别链路

DSH 的识别和调用依赖以下组件：

1. `@deepseek-ai/dsh-skill`：Skill 注册表。
2. `@deepseek-ai/dsh-skill-filesystem`：从项目、用户或自定义目录发现本地 Skill。
3. `@deepseek-ai/dsh-tool-skill`：向 Agent 提供 Skill 目录和加载工具。

Skill 的 YAML frontmatter 至少需要 `name` 与 `description`。BigFish 的名称必须为合法 kebab-case：`bigfish-sculta-skill`。

如果某个 DSH Profile 没有挂载上述 Provider/Consumer，单纯复制文件不会自动使模型获得 Skill 能力；需要先确认该 Profile 的 Skill 组件已启用。

## 4. 安装

### Windows PowerShell（用户级）

在本仓库目录中运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Scope User
```

默认目标目录：
- 设置了 `DSH_HOME`：`$env:DSH_HOME\skills\bigfish-sculta-skill`
- 未设置：`$HOME\.dsh\skills\bigfish-sculta-skill`

### Windows PowerShell（项目级）

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Scope Project -ProjectRoot "C:\path\to\your\project"
```

项目级目标目录为 `.dsh\skills\bigfish-sculta-skill`。

### Git 克隆

```powershell
git clone https://github.com/sususgh/bigfish-sculta-skill.git
```

将仓库目录直接放进上面列出的任一已启用 Skill 根目录即可；确保 `SKILL.md` 位于 `bigfish-sculta-skill\SKILL.md`。

## 5. 验证 DSH 是否识别

1. 在 DSH 中打开使用目标 Skill 根目录的 Agent/Profile。
2. 新建会话或刷新 Skill catalog。
3. 确认 Skill 列表中出现 `bigfish-sculta-skill`。
4. 通过普通聊天提出：“请加载 bigfish-sculta-skill，并报告你加载到的技能名称和能力边界。”
5. 也可以在支持用户显式调用 Skill 的 DSH 版本中输入 `/bigfish-sculta-skill`。

**通过标准：** DSH 的 Skill catalog 出现该名称，且 Agent 能通过 Skill loader 读取完整 `SKILL.md`。只看到磁盘文件不算通过；仅凭模型声称“知道大肥鱼”也不算通过，必须检查实际加载结果或工具记录。

## 6. 重要区分

- Skill 被 DSH 识别：只证明指令包能被加载。
- Sculta MCP 连接成功：证明几何建模工具可被 Agent 调用。
- AI 3D 后端可用：证明相应生成模型和推理服务已安装并可调用。
- 产物导出、验证和运行测试：必须逐项执行并记录结果。

四个层级不能互相替代。

## 7. 官方参考

- DSH Skill 子系统：https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md
- DSH 本地 Skill Provider：https://github.com/deepseek-ai/deepseek-harness/tree/master/packages/skill/skill-filesystem
- DSH Skill Loader：https://github.com/deepseek-ai/deepseek-harness/tree/master/packages/skill/tool-skill
- Sculta Agent Setup：https://github.com/wrong-nebula/sculta/blob/main/docs/agent-setup.md
