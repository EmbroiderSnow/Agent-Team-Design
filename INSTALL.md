# 安装说明

## 安装模式

### User scope

适合个人在所有仓库复用。安装器不会覆盖已有 Agent 文件；同名文件默认备份后更新。`config.toml` 中已有的 Agent 参数保持不变，只补充缺失项。

```bash
./install.sh --scope user
```

### Project scope

适合团队把工作流随仓库版本化。

```bash
./install.sh --scope project --target . --apply-agents-md
```

不希望修改 `AGENTS.md` 时去掉 `--apply-agents-md`。安装器仍会生成 `AGENTS.agent-team-snippet.md` 供手工合并。

### Plugin scope

适合通过 Codex 插件浏览器启用/禁用 Skills。

```bash
./install.sh --scope plugin
```

插件格式只原生分发 Skills。项目级 custom agents 和 `.codex/config.toml` 仍需运行 user/project 安装模式；因此完整部署建议：

```bash
./install.sh --scope plugin
./install.sh --scope user
```

或只使用 user/project 模式。

## 安装后验证

1. 重启 Codex 或开启新会话。
2. 在 CLI/IDE 输入 `$` 或 `/skills`，确认以下 Skills 可见：
   - `agent-team-designer`
   - `agent-team-runner`
   - `workflow-auditor`
3. 让 Codex列出可用 subagents，确认 `architecture_explorer`、`implementation_worker`、`independent_reviewer` 等角色存在。
4. 执行：

```bash
python3 ~/.codex/agent-team-workflow/validate_team_spec.py   ~/.codex/agent-team-workflow/examples/cross-module-feature/team-spec.json
```

## 配置合并行为

安装器为 `[agents]` 建议以下默认值：

```toml
[agents]
max_threads = 4
max_depth = 1
job_max_runtime_seconds = 1200
interrupt_message = true
```

已有键不会被覆盖。需要更高并发时，应先通过运行数据确认任务确实可并行。

## 卸载

macOS/Linux：

```bash
./uninstall.sh --scope user
```

项目级：

```bash
./uninstall.sh --scope project --target /path/to/repository
```

卸载器只删除本套件已知文件，不删除 `config.toml` 中的参数，也不自动移除 `AGENTS.md` 管理块；后者可手工删除标记区间。
