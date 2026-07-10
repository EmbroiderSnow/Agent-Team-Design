# 架构设计

## 五层模型

```text
Skills decide
Configurations constrain
Agents execute
Tools verify
Orchestrator guarantees
```

### Skills

负责需要模型推理和上下文适配的部分：负载画像、拓扑选择、角色合同、DAG、稳定性方案、执行策略和复盘。

### Configuration

`AGENTS.md` 保存仓库长期规则；`.codex/agents/*.toml` 定义角色能力；`.codex/config.toml` 定义并发和深度上限。

### Agents

自定义角色保持窄职责。探索者和 Reviewer 默认只读；Worker 与 Integrator 才能写入。

### Deterministic tools

负责 DAG、Schema、写入冲突、高风险门禁和输出合同检查。测试、lint、类型检查和安全扫描仍由仓库原有工具执行。

### Orchestrator

Codex 父 Agent 负责单次会话内的波次调度。跨会话持久状态、队列、恢复和全局预算应交给外部调度系统。

## 决策边界

- Skill 可以设计超时和重试，但不能独立强制执行长期状态机。
- Skill 可以声明只读，但安全边界必须通过 `sandbox_mode` 和运行时权限落实。
- Skill 可以解释测试结果，但通过/失败应以命令退出码和结构化输出为准。
- 插件原生分发 Skills；custom agents 和项目配置由本套件安装器部署。
