# 稳定性与评测

## 核心指标

- task_success_rate
- first_pass_success_rate
- reviewer_rejection_rate
- merge_conflict_rate
- retry_rate
- human_intervention_rate
- p50/p95 latency
- token/cost class
- escaped_defect_rate

## 测试矩阵

- 正常路径
- 模糊需求
- 子 Agent 异常退出
- 超时
- 写入冲突
- 无效结构化输出
- 工具不可用
- 上下文过大
- 重试耗尽
- Prompt injection
- 多次运行方差
- 历史任务回归

## 发布门槛建议

初始试运行阶段：

- 至少 20 个代表性任务
- 无无限重试或递归委派
- 高风险任务 100% 具备人工门禁
- 并行写入冲突率低于 5%
- Reviewer 严重缺陷漏检为 0

生产阶段应按业务风险调整，不应把上述阈值视为通用合规标准。
