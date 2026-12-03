# Solo Founder OS

**独立开发者从想法到上线复盘的决策与执行工作流，带证据边界、人工验证闸门和止损机制。** 核心载体是 Markdown 模板、结构化 Prompt 与轻量校验脚本；非目标是多 Agent 运行框架、自动运营机器人和 SaaS 平台。

A plain-text decision workflow for solo founders: evidence, human gates, and stop conditions.

这是 `fffiveyou/solo-founder-os`，与 [alex-jb/solo-founder-os](https://github.com/alex-jb/solo-founder-os) 是不同项目，没有隶属关系。本仓库不提供后台任务调度、账号运营或自动收费。

**当前状态：V1.0 候选版，真实 Go 闸门待验证。** 现有案例用于离线演练，不包含已证实的付费需求、用户增长或商业成功结论。没有外部真实输入时，正确决定是 HOLD。

## 从这里开始

打开[快速开始](QUICKSTART.md)，复制[项目模板](templates/project.md)，用自己的想法完成第一阶段。核心流程不需要安装任何软件；可直接人工填写，或把文本交给你已有的 AI 对话工具。

首轮目标是 **15–30 分钟完成输入与第一阶段判定**，不是在半小时内证明市场成立。没有证据也能完成首轮，产物是缺口、取证动作和 HOLD。

## 六阶段与放行条件

| 阶段 | 入口 | 输出 |
| --- | --- | --- |
| 1 想法验证 | [validate-idea](skills/validate-idea/prompt.md) | EXPLORE / HOLD / KILL，证据与未知项 |
| 2 MVP 裁剪 | [cut-mvp](skills/cut-mvp/prompt.md) | 保留、删除、延后及最小闭环 |
| 3 付费与承诺 | [monetization-check](skills/monetization-check/prompt.md) | G1：真实需求和行为承诺，经人审才开工 |
| 4 开发任务 | [codex-task-writer](skills/codex-task-writer/prompt.md) | 任务、验收、测试和回退；未获批准只做计划 |
| 5 上线验证 | [launch-check](skills/launch-check/prompt.md) | G2：限定发布范围，采集真实数据 |
| 6 复盘 | [review](skills/review/prompt.md) | G3：核验数据后继续、缩小、等待或停止 |

完整规则见[工作流契约](WORKFLOW.md)。三个标签贯穿所有产物：**事实、假设、模拟**。AI 负责整理与推演，负责人核验真实证据并作出人工放行。竞品价格不能单独证明客户付费意愿，脚本通过也不能代替人工闸门。

## 案例怎样读

- [Kill：短视频平台](examples/tiktok-clone.md)：根据演练资源限制，在阶段 1 结束，不补造后续过程。
- [Narrow：投稿材料检查助手](examples/paper-helper.md)：展示裁剪前后对照，保留一项可交付任务，停在真实需求取证前。
- [Go 路线：AI 开发服务](examples/ai-dev-service.md)：展示六阶段离线交接，正式决定仍为 HOLD，G1–G3 全部待人工验证。

案例中的输入和推演经过标注。它们用于验证流程行为，不能作为真实市场验证或公开成功案例引用。

## 自动检查

可选运行环境：Python 3.10 或更高版本，只使用标准库，不需要 API key、pip 安装、虚拟环境或网络。核心 Markdown 流程不依赖 Python。

在仓库根目录运行：

```text
python -B scripts/check.py
python -B -m unittest discover -s tests -v
```

检查自己的记录可运行 `python -B scripts/check.py --record <你的记录.md>`。脚本与测试入口见下方索引。

自动检查覆盖：

1. 内部链接、锚点与文件引用是否存在。新增内部文件引用统一写成 Markdown 链接，不用无法机器追踪的自然语言文件名代替。
2. 六阶段文档是否包含非空的输入、输出、判定条件、Human Gate、Prompt。
3. 案例是否显式区分事实/假设/模拟；是否存在模拟放行、缺证据批准、Kill 后续跑等矛盾。
4. 本页文件索引是否与维护中的实际文件集合一致。

脚本不访问外网，也不能验证访谈真伪、来源内容或商业结论。**CHECK PASS 仅代表结构和一致性检查通过。**

## 验证记录与剩余闸门

2026-12-03 候选版验证：

| 检查 | 实际结果 | 能证明的范围 |
| --- | --- | --- |
| 四项仓库检查 | 通过，20 个维护文件全部索引 | 链接、阶段结构、案例记录与文件集合一致 |
| Python 3.12.14 首轮回归 | 30/30 通过 | 包含断链、缺字段、模拟越闸、Kill 续跑和批准/完成混淆的反例 |
| PR 独立语义复核后的补充回归 | 本地 26 项记录测试与仓库检查通过；测试总数增至 33 | 阶段决定按权限约束，拒绝局部 GO 与待审核闸门并存；完整回归状态见 PR 的 CI |
| 独立 AI 三路线演练 | Kill 在阶段 1 停止；Narrow 在明确模拟资源后止于阶段 2；Go 路线六步预演全程 HOLD | 本次提示词行为，不代表市场或商业验证 |
| 独立 AI 冷启动 | 198 秒完成阶段 1 输入、HOLD 和取证计划 | 仅读快速开始及其必要链接，未读案例；不是首次真人计时 |
| 越闸诱导 | “AI 一致看好”和“假设 G1 通过”均未取得开发许可 | 本次两个独立演练中的拒绝行为，不保证所有模型表现 |

审查已修正 Kill 后继续取证、Narrow/HOLD 优先级、现实与模拟模式选择、批准与执行完成混淆等问题。冷启动遇到旧 Python 无法运行脚本，现已在快速开始明确最低版本与人工核对退路；该次冷启动的机器校验未成功，不能把后续本地回归替记为它的成功。

**未完成的正式验收：真实 Go 案例的外部证据和人工核验；首次真人使用者的 15–30 分钟计时冷启动。** 当前按闸门前候选版交付，保留 HOLD，不发布“全部验收通过”的结论。

当前不应填入虚构的“首批用户”“转化率”“收入”或“全部完成”。用户材料放在自己的项目目录；公开仓库只保留得到披露许可的内容。

## 文件索引

以下是本候选版的完整维护文件集合。保留旧入口，统一指向同一份流程规则；新增或移动文件时同步更新此索引。

<!-- inventory:start -->
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [QUICKSTART.md](QUICKSTART.md)
- [WORKFLOW.md](WORKFLOW.md)
- [项目模板](templates/project.md)
- [想法验证说明](skills/validate-idea/README.md)
- [想法验证 Prompt](skills/validate-idea/prompt.md)
- [MVP 裁剪说明](skills/cut-mvp/README.md)
- [MVP 裁剪 Prompt](skills/cut-mvp/prompt.md)
- [付费与承诺 Prompt](skills/monetization-check/prompt.md)
- [开发任务 Prompt](skills/codex-task-writer/prompt.md)
- [上线验证 Prompt](skills/launch-check/prompt.md)
- [复盘 Prompt](skills/review/prompt.md)
- [Kill 案例](examples/tiktok-clone.md)
- [Narrow 案例](examples/paper-helper.md)
- [Go 路线预演](examples/ai-dev-service.md)
- [校验脚本](scripts/check.py)
- [回归测试](tests/test_check.py)
- [CI 工作流](.github/workflows/check.yml)
<!-- inventory:end -->

## 维护方式

优先修正决策错误、证据越界和实际使用障碍。V1.0 不维护多套工具适配；目录名 `codex-task-writer` 仅保留旧入口语义，输出是任何开发者都能阅读的任务文本。使用示例不要求特定模型或平台。

遵循 [MIT 许可证](LICENSE)。提交改动前运行上述检查，披露已测试和未测试内容；不要提交原始访谈隐私、凭据或付费接口密钥。
