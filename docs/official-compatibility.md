# 官方兼容性基线

本套件按 2026-07-10 可用的 Codex 官方约定构建：

- Skills：`https://learn.chatgpt.com/docs/build-skills`
- Custom agents / Subagents：`https://learn.chatgpt.com/docs/agent-configuration/subagents`
- AGENTS.md：`https://learn.chatgpt.com/docs/agent-configuration/agents-md`
- Plugins：`https://learn.chatgpt.com/docs/build-plugins`
- Hooks：`https://learn.chatgpt.com/docs/hooks`

采用的路径：

- Repo Skills：`.agents/skills/<skill>/SKILL.md`
- User Skills：`~/.agents/skills/<skill>/SKILL.md`
- Project custom agents：`.codex/agents/*.toml`
- User custom agents：`~/.codex/agents/*.toml`
- Project config：`.codex/config.toml`
- User config：`~/.codex/config.toml`
- Plugin manifest：`.codex-plugin/plugin.json`

插件本身原生分发 Skills。custom agents 和 Agent 并发配置通过 `install.sh` / `install.ps1` 部署，因为它们属于 Codex 项目或用户配置层。

本版本不默认捆绑 lifecycle hooks。原因是非托管 hooks 需要单独信任，而且对所有会话自动执行会提高侵入性。稳定性门禁由显式 Skills 和确定性脚本执行。
