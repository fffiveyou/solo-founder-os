# Go 路线预演：固定范围的 AI 开发服务

这是六阶段的**离线模拟交接**，正式决定 **HOLD**，真实流程停在 G1。没有真实客户、访谈、订单、交付或上线指标。它不是已经完成验收的真实 Go 案例。

## 设想与六步产物

| 阶段 | 本次产物 | 实际状态 |
| --- | --- | --- |
| 1 想法验证 | 明确一类商家、一项展示服务的问题 | 假设，待真实需求确认 |
| 2 MVP 裁剪 | 一页介绍、商家自有咨询入口、一次内容确认 | 纸面范围；不做支付、会员、CRM |
| 3 付费与承诺 | 缺口和取证动作 | G1 PENDING，禁止正式开发 |
| 4 开发任务 | 内容确认、静态页、链接检查、验收草案 | 模拟计划，未执行 |
| 5 上线验证 | 发布检查与指标采集方案 | G2 PENDING，未发布 |
| 6 复盘 | 暂无数据，不能下效果结论 | G3 PENDING，HOLD |

阶段 4–6 只演示前后如何交接；它们不是在 G1 之后真的继续执行。完整规则见[工作流契约](../WORKFLOW.md)。

## 证据边界

- **事实**：无外部客户需求、真实价格、交付或上线事实。
- **假设**：商家需要一页介绍；固定范围可能更易沟通；有人愿意提供合规素材参与试用。具体报价未知。
- **模拟**：服务设想、纸面功能裁剪和后续任务/验证方案。未构造任何访谈原话、点击量、收入或人审签名。

## 真实 Go 仍需带回什么

1. 目标用户真实问题、当前替代方式和可追溯原话/观察，注明日期与获准披露范围。
2. 真实行为承诺，例如明确同意试用并提供素材；付费承诺与仅愿试用必须分开。
3. 如涉及付费，核实适用的定价来源、货币与单位，并记录客户对具体报价的真实回应；竞品报价不等于客户付费意愿。
4. 负责人确认资源上限、观察窗口、继续/停止门槛和批准范围，再签署 G1。
5. 后续实际交付和测试、G2 发布许可、真实上线数据与 G3 核验，逐步填写，不能预填。

当前没有上述真实输入，因此维持 HOLD。免费服务也不能免除真实需求与试用承诺，只能避免声称付费意愿已验证。

## 机器记录

```json
{
  "schema_version": 1,
  "id": "ai-dev-service-go-rehearsal",
  "mode": "simulation",
  "route": "go",
  "decision": "HOLD",
  "development_allowed": false,
  "claims": [
    {
      "id": "S1",
      "kind": "simulation",
      "category": "constraint",
      "statement": "演练设想：为一类小商家制作单页服务介绍和咨询入口；按固定范围交付。",
      "source": "构造的服务项目输入",
      "observed_on": "",
      "limitations": "并非真实委托或已成交订单。"
    },
    {
      "id": "A1",
      "kind": "assumption",
      "category": "demand",
      "statement": "某类商家可能愿意用一页说明自己的服务并收集咨询。",
      "source": "项目提出者假设",
      "observed_on": "",
      "limitations": "需要真实需求原话与当前替代方式。"
    },
    {
      "id": "A2",
      "kind": "assumption",
      "category": "pricing",
      "statement": "固定范围报价可能比无限定制更易沟通；具体价格未知。",
      "source": "商业假设",
      "observed_on": "",
      "limitations": "没有竞品价格核验、采购意向或付款证据。"
    },
    {
      "id": "A3",
      "kind": "assumption",
      "category": "commitment",
      "statement": "至少有一个目标客户愿意提供合规素材并参加试用。",
      "source": "待验证的行为承诺",
      "observed_on": "",
      "limitations": "尚未获得任何人同意，不满足 G1。"
    },
    {
      "id": "S2",
      "kind": "simulation",
      "category": "other",
      "statement": "以下阶段 4–6 是纸面交接演练，没有开发、发布、访问量或收入。",
      "source": "离线流程演练",
      "observed_on": "",
      "limitations": "不能改变整体 HOLD 或任何 PENDING。"
    }
  ],
  "stages": [
    {
      "id": 1,
      "status": "SIMULATED",
      "decision": "HOLD",
      "inputs": [
        "目标用户暂定一种商家；具体行业待核验。",
        "问题和证据见 S1、A1。"
      ],
      "outputs": [
        "用户细分、当前替代方式和资源边界未知，第一阶段HOLD。",
        "后续仅按明确的模拟演练要求展示纸面交接，不认定真实需求或完成状态。"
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
        "scope": "仅纸面分析。"
      }
    },
    {
      "id": 2,
      "status": "SIMULATED",
      "decision": "HOLD",
      "inputs": [
        "服务范围：介绍页和咨询入口。",
        "资源上限未知，须由负责人填写。"
      ],
      "outputs": [
        "保留一页服务说明、商家自有咨询渠道链接与一次内容确认。",
        "删除支付、会员、自动回复、CRM、多租户后台。",
        "手工沟通与制作应如实告知客户。",
        "裁剪成果可以保留，但资源边界未知，阶段决定仍为HOLD。"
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
        "scope": "仅形成范围草案。"
      }
    },
    {
      "id": 3,
      "status": "BLOCKED",
      "decision": "HOLD",
      "inputs": [
        "缺少真实用户原话、试用承诺、价格证据和资源上限。"
      ],
      "outputs": [
        "G1 待审核：真实需求和行为承诺为必需；商业价格仍未验证。",
        "负责人先设定观察窗口和停止门槛，再取得获准记录的真实材料。",
        "没有证据，禁止开始正式开发。"
      ],
      "claims": [
        "A1",
        "A2",
        "A3"
      ],
      "gate": {
        "status": "PENDING",
        "reviewer": "",
        "reviewed_on": "",
        "evidence": [],
        "scope": "待批准的范围、资源和证据均未齐全。"
      }
    },
    {
      "id": 4,
      "status": "SIMULATED",
      "decision": "HOLD",
      "inputs": [
        "仅演练如何把阶段 2 范围交接给开发者；G1 未通过。"
      ],
      "outputs": [
        "计划任务：确认内容→制作静态页→检查咨询链接→负责人验收。",
        "验收草案：内容与已确认素材一致、核心入口可用、窄屏可读。",
        "任务工时未知；没有代码、测试通过或完成声明。"
      ],
      "claims": [
        "S2"
      ],
      "gate": {
        "status": "PENDING",
        "reviewer": "",
        "reviewed_on": "",
        "evidence": [],
        "scope": "继承未通过的 G1，只允许计划。"
      }
    },
    {
      "id": 5,
      "status": "SIMULATED",
      "decision": "HOLD",
      "inputs": [
        "没有实际构建产物、交付测试或发布授权。"
      ],
      "outputs": [
        "G2 待审核，未发布任何页面。",
        "采集计划：分别记录获准曝光、访问、咨询和来源，预先约定观察窗口与分母。",
        "不填入模拟点击量或成功转化率。"
      ],
      "claims": [
        "S2"
      ],
      "gate": {
        "status": "PENDING",
        "reviewer": "",
        "reviewed_on": "",
        "evidence": [],
        "scope": "无对外发布许可。"
      }
    },
    {
      "id": 6,
      "status": "SIMULATED",
      "decision": "HOLD",
      "inputs": [
        "没有上线或使用数据。"
      ],
      "outputs": [
        "G3 待审核，无法判断效果或付费意愿。",
        "六步纸面交接完成，真实流程仍停在 G1。",
        "下一步只收集真实证据，不把这个案例包装成 Go 成功。"
      ],
      "claims": [
        "A1",
        "A2",
        "A3",
        "S2"
      ],
      "gate": {
        "status": "PENDING",
        "reviewer": "",
        "reviewed_on": "",
        "evidence": [],
        "scope": "不得作出效果成立结论。"
      }
    }
  ]
}
```
