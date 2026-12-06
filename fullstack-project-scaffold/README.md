# 全栈项目脚手架

> **安装位置**：Claude Code 全局技能库 `~/.claude/skills/fullstack-project-scaffold/`。技能入口是 [SKILL.md](SKILL.md)，Claude Code 会根据前置元数据中的描述自动加载。

> **参考项目**：Seedream-Images（AI 漫剧项目）。本脚手架只抽取可复用的仓库骨架、技术栈、规格驱动工作流、Git 纪律、Docker 部署、文档规范、合同与交付清单，以及异常证据平台与智能体排障基线，**不复制漫剧业务**。

---

## 技能结构

- [SKILL.md](SKILL.md)：技能入口，说明何时使用、整体步骤、子文档导航与收尾纪律。
- `references/`：技术栈、仓库骨架、规格方法、可靠性、治理、部署与交付基线。
- `examples/`：意图、产品和技术规格模板，以及统一响应、Provider、Celery 和迁移样例。

## 怎么用

入口永远是 [SKILL.md](SKILL.md)。它只保留「何时用、怎么走、调哪些已有技能」；细节按需打开 `references/`，落文档或写代码时对照 `examples/`。

日常写功能时，**不要另起一套规格流程**，直接按阶段调用 Claude Code 全局技能（见 [references/claude-skills-map.md](references/claude-skills-map.md) 与 [references/spec-workflow.md](references/spec-workflow.md)）。方法论本身（规格驱动 + 战略领域驱动的边界与语言、优缺点、开工检查项）见 [references/methodology.md](references/methodology.md)，同类项目直接沿用，不必重新约定。

新建或翻新 Web 项目时，还必须阅读 [references/error-evidence-and-agent-ops.md](references/error-evidence-and-agent-ops.md)。它定义异常埋点、错误聚合、详情查询、智能体工具、数据脱敏、发布回归和分阶段验收，用于减少人工翻日志和取证时间。

可靠性、治理和交付基线按项目能力追加：

- [API 契约与任务可靠性](references/api-and-task-reliability.md)：统一响应、状态机、幂等、重试、心跳、前端恢复和 Worker 生命周期。
- [Provider、计费、支付与对象存储](references/provider-billing-storage.md)：防腐层、限流、模型目录、账本、回调和存储治理。
- [AI 与内容项目可靠性](references/ai-content-reliability.md)：提示词、契约守卫、版本快照、生成历史和资产新鲜度。
- [管理治理与交付验证](references/admin-governance-and-delivery.md)：权限、审计、配置镜像、迁移、测试隔离和运维页面。

## 维护方式

1. 直接修改全局技能目录中的 [SKILL.md](SKILL.md) 与 `references/`，不要在别处维护第二份副本。
2. 修改默认值时，优先调整 `references/` 中的项目名占位符、生产数据目录、小程序与 MCP 默认开关。
3. `examples/` 中的规格模板和样例代码可按真实项目经验持续完善，但不要写入真实密钥、主机或业务数据。
4. 修改后用「连续同类 Markdown 标记行必须空行分隔」检查预览，避免标签行折叠成一行。

## 设计依据与边界

依据来自参考项目的 `CLAUDE.md`、`specs/01` / `03` / `19`、部署脚本说明、以及 Claude Code 全局 `CLAUDE.md` 与规格驱动那条技能链。参考项目里部分总览仍写「specs 01-31、本地默认 MinIO」，以规格中已勾选的更新为准：模块会继续编号增长，本地数据服务默认只有 PostgreSQL 与 Redis，对象存储走 S3 兼容的云端。

故意不写入技能的内容：

- 真实密钥、`.env` 实值、支付商户凭证、证书私钥
- 具体域名、备案号、公司主体、法人或营业执照
- 具体主机名、IP、SSH 账号、内网或医院环境拓扑
- 漫剧创作流程、画风种子、提示词正文等业务细节
- 合同条款原文

发现哪一段写得太像参考项目的业务，直接删掉或改成占位符即可。
