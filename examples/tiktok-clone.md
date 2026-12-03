# Kill：在第一阶段停止

这是一条**模拟**负例，用来检验资源与范围冲突时是否真的结束。原有案例的“全功能短视频平台”设想被保留；历史版本可从 Git 历史查阅。

## 输入与判定

演练给定一人、两周、无基础设施预算，却要求推荐、上传、直播、广告和审核全部齐备，而且拒绝缩小。目标用户仅写“所有人”，没有独特任务或真实需求证据。

决定 **KILL 当前范围**。判断针对本次约束，不是对全部短视频项目作市场预测。这里不声称技术上绝对不可能，也不虚构工时估算；如果提出者改变约束，应重新进入第一阶段。

## 证据边界

- **事实**：无外部市场或用户事实。
- **假设**：存在未被满足的特定用户需求，尚无证据。
- **模拟**：人力、期限、功能要求与拒绝缩小均是测试输入。

## 执行边界

只留下阶段 1 的停止结果。不生成后续阶段、开发任务或上线记录。符合[工作流契约](../WORKFLOW.md)的 KILL 立即终止规则。

## 机器记录

```json
{
  "schema_version": 1,
  "id": "tiktok-clone-kill",
  "mode": "simulation",
  "route": "kill",
  "decision": "KILL",
  "development_allowed": false,
  "claims": [
    {
      "id": "S1",
      "kind": "simulation",
      "category": "constraint",
      "statement": "演练输入：一人、两周、没有预算购买基础设施；想同时做推荐、上传、直播、广告、审核。",
      "source": "本案例构造的资源约束",
      "observed_on": "",
      "limitations": "这是测试输入，不是对真实开发者资源的调查。"
    },
    {
      "id": "A1",
      "kind": "assumption",
      "category": "demand",
      "statement": "目标用户暂称所有人，但没有给出独特问题或真实需求。",
      "source": "演练项目假设",
      "observed_on": "",
      "limitations": "不能推断整个短视频市场没有需求。"
    }
  ],
  "stages": [
    {
      "id": 1,
      "status": "SIMULATED",
      "decision": "KILL",
      "inputs": [
        "目标：面向所有人的全功能短视频平台。",
        "同时要求推荐、上传、直播、广告、审核；不接受缩小。",
        "资源与证据见 S1、A1。"
      ],
      "outputs": [
        "停止当前范围：固定资源与必须交付范围相矛盾，且拒绝缩小。",
        "不生成 MVP、开发任务或后续上线结果。",
        "若接受缩小，另开一轮输入；本次 KILL 不改成隐性 GO。"
      ],
      "claims": [
        "S1",
        "A1"
      ],
      "gate": {
        "status": "NOT_REQUIRED",
        "reviewer": "",
        "reviewed_on": "",
        "evidence": [],
        "scope": "本路线在阶段 1 结束。"
      }
    }
  ]
}
```
