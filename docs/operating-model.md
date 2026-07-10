# 运行模型

## 阶段

1. Intake：明确目标、约束、验收标准和禁止事项。
2. Profile：对六个维度评分。
3. Design：选择拓扑、角色和任务 DAG。
4. Static validation：运行 `validate_team_spec.py`。
5. Execute：按 DAG 波次启动 subagents。
6. Gate：运行命令、Schema、独立审查或人工审批门禁。
7. Integrate：合并结果并运行全量验证。
8. Retrospective：记录冲突率、重试率、拒绝率、成本和人工介入。

## 六维负载画像

每项 0–4：

- decomposability：可拆分程度
- coupling：子任务耦合程度
- uncertainty：对需求、代码和方案的不确定性
- risk：安全、数据、迁移、兼容和业务风险
- verifiability：客观验证能力
- repetition：同构重复程度

## 默认路由

- 原子、低风险任务：single-agent
- 不确定性高：explore-plan-execute
- 可拆分高、耦合低：parallel-specialists
- 风险中等：generate-review-revise
- 风险高：high-risk-gated
- 大量同构条目：batch-workers
- 其余：plan-execute-review

## 执行纪律

- 父 Agent 统一调度，subagents 不直接互相协调。
- 同一文件或同一所有权域不允许多个并行 Writer。
- 每个任务必须有 `acceptance_criteria` 和 `output_contract`。
- 重试必须有原因分类和上限，不允许静默无限重试。
- 风险评分 3 或 4 时必须存在 human-approval gate。
