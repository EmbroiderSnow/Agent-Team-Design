# Codex Agent Team Workflow Kit

一套可安装到 Codex 的多 Agent 工作流设计、执行和稳定性验证套件。

版本：`1.0.0`

## 核心能力

- 将任务转换成结构化负载画像。
- 选择最小可靠团队拓扑，而不是固定启动大量 Agent。
- 生成角色合同、任务 DAG、权限边界、并发限制和失败策略。
- 静态校验 DAG、角色引用、写入冲突、独立审查和高风险门禁。
- 按拓扑波次运行 Codex subagents，并执行验收门禁。
- 对运行报告进行回顾，输出可操作的工作流改进建议。

## 套件结构

```text
.codex-plugin/plugin.json      标准 Codex 插件清单
skills/                        9 个可组合 Skills
templates/project/             项目级 Codex 配置和角色模板
tools/                         安装、配置合并和自检工具
examples/                      三种复杂度的完整示例
docs/                          架构、运行模型、定制和评测说明
```

## 快速安装

### 安装到当前用户

macOS/Linux：

```bash
unzip codex-agent-team-workflow-1.0.0.zip
cd codex-agent-team-workflow-1.0.0
./install.sh --scope user
```

Windows PowerShell：

```powershell
Expand-Archive .\codex-agent-team-workflow-1.0.0.zip
cd .\codex-agent-team-workflow-1.0.0
.\install.ps1 -Scope user
```

用户安装会复制：

- Skills → `~/.agents/skills/`
- 自定义 Agents → `~/.codex/agents/`
- 辅助工具 → `~/.codex/agent-team-workflow/`
- 将缺失的 `[agents]` 默认值安全合并进 `~/.codex/config.toml`

### 安装到指定项目

```bash
./install.sh --scope project --target /path/to/repository --apply-agents-md
```

项目安装会复制：

- Skills → `<repo>/.agents/skills/`
- 自定义 Agents → `<repo>/.codex/agents/`
- 辅助工具 → `<repo>/.codex/agent-team-workflow/`
- 模板 → `<repo>/agent-team/`
- 将 Agent Team 管理块追加或更新到 `<repo>/AGENTS.md`

### 作为本地插件市场安装

```bash
./install.sh --scope plugin
```

该模式会把插件复制到 `~/.codex/plugins/codex-agent-team-workflow`，并安全更新 `~/.agents/plugins/marketplace.json`。随后在 Codex CLI 输入 `/plugins`，安装 **Codex Agent Team Workflow**，并开启新会话。

## 使用

设计工作流：

```text
$agent-team-designer 为“跨前后端增加组织级 RBAC”设计最小可靠 Agent Team，输出到 agent-team/team-spec.json。
```

执行工作流：

```text
$agent-team-runner 执行 agent-team/team-spec.json。严格遵循 DAG、并发限制、写入所有权和验收门禁。
```

审计现有设计：

```text
$workflow-auditor 审计 agent-team/team-spec.json，重点检查并行写入、审查独立性、失败恢复和可验证性。
```

## 设计原则

1. 优先使用能够完成任务的最小团队。
2. 探索和审查优先并行；高耦合写入优先串行。
3. Reviewer 与实现者分离。
4. 文字指令不是安全边界；权限由 Codex sandbox 和工具配置落实。
5. Skill 负责决策和方法，脚本负责确定性检查，Orchestrator 负责长期状态。
6. 默认 `max_depth = 1`，避免递归 fan-out。

## 依赖

- Python 3.9+
- Codex CLI、IDE extension 或 ChatGPT desktop Codex
- 校验和测试脚本仅使用 Python 标准库

## 自检

```bash
python3 tests/run_tests.py
```

## 许可

MIT License。见 `LICENSE`。
