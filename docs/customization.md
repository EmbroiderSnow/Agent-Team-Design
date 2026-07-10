# 定制指南

## 调整评分规则

编辑 `skills/workload-profiler/references/scoring-rubric.md`，并同步调整 `tools/score_workload.py` 的确定性路由。修改后运行 `python3 tests/run_tests.py`。

## 增加拓扑

1. 在 `skills/team-topology-designer/references/topology-catalog.md` 中定义适用条件、优势、风险和停止条件。
2. 在 `assets/schemas/team-spec.schema.json` 的 `topology.name` 枚举中加入名称。
3. 在 `tools/validate_team_spec.py` 的 `ALLOWED_TOPOLOGIES` 中加入名称。
4. 添加有效和无效测试样例。

## 增加角色

1. 在 `templates/project/.codex/agents/` 添加 TOML。
2. 必须包含 `name`、`description`、`developer_instructions`。
3. 按职责选择 `read-only` 或 `workspace-write`。
4. 在角色指令中定义输入、输出、禁止事项和停止条件。
5. 不要固定模型，除非组织已经验证该模型在目标任务上的表现。

## 接入仓库验证

在 Team Spec 的 `gates` 中加入命令门禁，例如：

```json
{
  "id": "unit-tests",
  "type": "command",
  "after_tasks": ["implementation"],
  "command": "pytest -q",
  "required": true
}
```

命令应来自仓库 `AGENTS.md`、README、CI 或已验证脚本，不应凭空猜测。
