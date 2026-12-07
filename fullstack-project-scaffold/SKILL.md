---
name: fullstack-project-scaffold
description: 搭建或翻新全栈 Web 项目，固化 FastAPI、Vue 3、PostgreSQL、Docker 默认栈，以及规格驱动（SDD）加战略领域驱动（借边界与语言、不借目录仪式）的工作方式。内置 API 契约、任务可靠性、Provider 与计费存储、AI 内容治理、管理审计、交付验证，以及异常证据平台、MCP 故障排障、状态筛选与受控处置基线。在新建同类项目、翻新现有 Web 项目、从参考项目提炼脚手架，或需要复用技术架构与交付流程时使用。
---

# 全栈项目脚手架

从参考项目 Seedream-Images 抽出一套可复用的全栈项目工作方式：先定骨架和约定，再按规格写代码，用同一套检查与部署脚本交付。方法论是规格驱动（SDD）加上战略领域驱动——借「边界与语言」，不借「目录与仪式」，细节见 [references/methodology.md](references/methodology.md)。所有项目还必须建立异常证据平台：把重复错误、任务失败和日志噪声变成可查询、可关联、可修复验证的证据，并为智能体提供白名单工具。最新 MCP 故障排障、四态处置、状态筛选与发布回归见 [references/mcp-faults-reference.md](references/mcp-faults-reference.md)，通用异常证据基线见 [references/error-evidence-and-agent-ops.md](references/error-evidence-and-agent-ops.md)。API 契约、任务可靠性、Provider、计费存储、AI 内容治理、管理审计和交付验证分别见 [api-and-task-reliability.md](references/api-and-task-reliability.md)、[provider-billing-storage.md](references/provider-billing-storage.md)、[ai-content-reliability.md](references/ai-content-reliability.md)、[admin-governance-and-delivery.md](references/admin-governance-and-delivery.md)。其余细节按需打开 `references/`，模板在 `examples/`。

## 何时使用

- 新建一个与参考项目同类的全栈项目（API + 工作台 + 管理后台 + 异步任务 + 对象存储）
- 从已有项目抽取脚手架，避免每次重述技术栈、目录、Git、部署、文档和交付流程
- 已有仓库，但要把「规格驱动 + 默认栈 + 部署方式」对齐到这套约定
- 新建或翻新 Web 项目，需要减少翻日志和人工取证时间，建立异常详情查询、智能体排障接口和发布回归能力

不适用于：纯静态站点、与本默认栈无关的 Cloudflare Workers / Rust 服务，或只改一句文案的小修补。

## 这是什么 / 不是什么

**是**：可复用的层——仓库骨架、默认技术栈、规格产物链、Git 与检查纪律、Docker 部署、文档规范、合同与交付清单、API 与任务可靠性、Provider 与计费存储、AI 内容治理、管理审计、交付验证、异常证据平台与智能体排障基线，外加样例代码和规格模板。

**不是**：把参考项目整仓复制出去，也不是再发明一套与全局技能平行的规格流程。新功能仍按阶段**命名调用**已有 Claude Code 技能。

## 动手前先确认

沿用全局 `CLAUDE.md` 纪律，确认是动手的分水岭——确认前不擅自改，确认后可自主推进：

1. 用自己的话复述目标与成功标准，列出假设和可选方案，等用户拍板。
2. 把任务写成可验证目标（「加校验」→「为非法输入写测试并让它通过」）。
3. 多步骤任务按「步骤 → 验证」列出；禁止悄悄从 A 滑到 B、C。
4. 确认异常证据边界：采集哪些出口、保存哪些字段、哪些数据不能给智能体、是否需要 MCP、发布后如何验证修复。
5. 确认可靠性边界：是否有长任务、外部依赖、计费支付、对象存储、AI 生成和管理后台；按项目阶段选择对应基线。
6. 简体中文写文档、注释、提交信息；专有技术名词可直接用，一般英文词放中文后括号。
7. Markdown 中两个及以上「以同类标记开头」的行必须空行（或块引用内的裸 `>`）分隔；表格、列表、标题、代码块内不要乱插空行。

## 整体步骤

### A. 新建或抽取一个同类项目

1. **对齐产品边界**（先确认，再铺目录）
   - 要不要管理后台、支付、小程序、MCP、多模态生成，由用户拍板。默认 Web 全栈；后三项按需加。
   - 产出：一页范围说明（可先写根目录意图，不必马上拆模块）。
2. **铺仓库骨架** → [references/repo-layout.md](references/repo-layout.md)
   - 单体仓：`backend/` `frontend/` `specs/` `docs/` `scripts/`，可选 `mcp/` `miniprogram/`；`contracts/` 本地保留、不进 Git。
   - 根目录放 `Makefile`、`CLAUDE.md`（把本约定缩写进去）、`.gitignore`、`.dockerignore`。
3. **落默认技术栈与环境约定** → [references/stack.md](references/stack.md)
   - 按分类准备 `.env.example`（只给变量名与注释，不填真实密钥）。缺失必填项必须启动失败。
4. **写入开发与文档约定** → [references/docs-conventions.md](references/docs-conventions.md)、[references/git-discipline.md](references/git-discipline.md)、[references/methodology.md](references/methodology.md)
   - `specs/` 是唯一主源；`docs/` 只放调研、领域知识、运维手册。
   - 把「先规格后代码；规格里写边界和语言；只在关键域严格」写进项目手册，不必每次重约定。
5. **配成本地启动与检查**
   - 开发 compose 只起 PostgreSQL 18 与 Redis 7；API 与 Worker 在本机跑。
   - 提交前 `make verify`（类型检查 + 单测快档）；合入 `dev` 前 `make check`（含连库测试）。
6. **落 API 契约与任务可靠性基线** → [references/api-and-task-reliability.md](references/api-and-task-reliability.md)
   - 统一响应、错误码、全局异常出口和追踪标识。
   - 长任务使用状态机、幂等、重试、心跳、僵尸扫描和孤儿回收。
   - 前端使用 SSE/WebSocket 加轮询兜底，刷新后恢复在途任务。
   - Worker 复用事件循环，并在任务边界清理后台协程。
7. **按项目能力落可靠性模块**
   - Provider、限流、模型目录、计费、支付与对象存储 → [references/provider-billing-storage.md](references/provider-billing-storage.md)
   - AI 提示词、版本快照、生成历史与资产新鲜度 → [references/ai-content-reliability.md](references/ai-content-reliability.md)
   - 管理权限、审计、配置镜像、迁移与分层验证 → [references/admin-governance-and-delivery.md](references/admin-governance-and-delivery.md)
   - 没有对应能力时跳过，不提前实现。
8. **配置异常证据平台与智能体排障基线** → [references/error-evidence-and-agent-ops.md](references/error-evidence-and-agent-ops.md)、[references/mcp-faults-reference.md](references/mcp-faults-reference.md)
   - 统一采集接口异常、后台任务失败、外部依赖错误和纯日志兜底错误。
   - 建立错误事件、错误聚合、详情查询、四态处置、发布关联和复发观察。
   - 关键链路优先内部结构化埋点；日志采集作为兜底，不能把日志当唯一数据源。
   - MCP 查询工具默认只读；故障与异常状态可提供受控写工具，但必须显式鉴权、审计、确认、幂等并遵守状态机。
   - 不开放任意 SQL、脚本、文件读取、任务重试或任务取消。
   - 第一阶段先做“发现、定位、修复、验证”，不引入 Kafka、数据湖和全量可观测平台。
9. **配好部署脚本** → [references/docker-deploy.md](references/docker-deploy.md)
   - 基础镜像一次上传，源码 rsync 增量同步；`scripts/deploy.sh init` / `update`。
10. **准备合同与交付清单（类别即可）** → [references/contracts-delivery.md](references/contracts-delivery.md)
11. **需要沉淀时再写入知识库**：调用 `knowledge-distill`，不要把主机清单或密钥写进文档。

### B. 项目内做新功能（调用已有技能，不要另起炉灶）

完整映射见 [references/spec-workflow.md](references/spec-workflow.md) 与 [references/claude-skills-map.md](references/claude-skills-map.md)。主链：

```
capture-intent
  → write-product-spec / write-tech-spec
  → blind-spot-scan
  → implement-specs（由 spec-driven-implementation 编排）
  → review-and-iterate
  → 用户明确下令后 squash 合入 dev（需要正式 PR 时再调 create-pr）
```

- 小型缺陷修复、简单重构、无歧义的窄界面调整，可跳过规格环，但仍要 `make verify`，合入 `dev` 仍须用户下令。
- 新增接口、后台任务、外部依赖或状态机时，同时检查异常证据：统一出口、关联标识、脱敏、聚合、详情查询和发布后复发观察。
- 新增长任务时同时实现幂等、重试分类、心跳、僵尸扫描、前端恢复和失败补偿；不能只写一个 Worker 函数。
- 新增 Provider、计费、支付、对象存储、AI 生成或管理操作时，按对应参考文档补齐契约、审计和验收项。
- 智能体工具以只读查询为默认；故障/异常状态可提供受控写工具，但必须显式 API、人工确认、审计和状态机约束。任务重试、取消、改配置、改代码和发布仍不进入 MCP。
- 并行多任务时调 `git-worktree-parallel`；冲突时调 `resolve-merge-conflicts`。
- 线上排障调 `remote-ops` 的**动作类别**（看日志、查 Nginx、管 Docker、跑部署），不要把具体服务器清单抄进新项目文档。

## 子文档与样例

| 需要什么 | 打开 |
|---------|------|
| 默认技术栈与选型理由 | [references/stack.md](references/stack.md) |
| 仓库骨架、Makefile、本地启动 | [references/repo-layout.md](references/repo-layout.md) |
| 规格驱动与战略领域驱动（优缺点与沿用检查项） | [references/methodology.md](references/methodology.md) |
| 异常证据平台、埋点、数据边界、MCP 与发布回归 | [references/error-evidence-and-agent-ops.md](references/error-evidence-and-agent-ops.md) |
| MCP 故障排障工具、四态处置、状态筛选与后台交互 | [references/mcp-faults-reference.md](references/mcp-faults-reference.md) |
| API 契约、任务状态机、幂等、心跳、前端恢复与 Worker 生命周期 | [references/api-and-task-reliability.md](references/api-and-task-reliability.md) |
| Provider、限流、模型目录、计费账本、支付回调与对象存储 | [references/provider-billing-storage.md](references/provider-billing-storage.md) |
| AI 提示词、契约守卫、版本快照、生成历史与资产新鲜度 | [references/ai-content-reliability.md](references/ai-content-reliability.md) |
| 管理权限、审计、配置镜像、迁移、分层验证与运维页面 | [references/admin-governance-and-delivery.md](references/admin-governance-and-delivery.md) |
| 规格产物链与技能衔接 | [references/spec-workflow.md](references/spec-workflow.md) |
| 分支、提交、检查纪律 | [references/git-discipline.md](references/git-discipline.md) |
| Docker 与线上部署 | [references/docker-deploy.md](references/docker-deploy.md) |
| 文档双层与排版约定 | [references/docs-conventions.md](references/docs-conventions.md) |
| 合同与交付类别清单 | [references/contracts-delivery.md](references/contracts-delivery.md) |
| 全局技能何时调用 | [references/claude-skills-map.md](references/claude-skills-map.md) |
| 意图 / 产品 / 技术规格模板 | [examples/intent.md](examples/intent.md)、[examples/PRODUCT.md](examples/PRODUCT.md)、[examples/TECH.md](examples/TECH.md) |
| 统一响应、Provider、Celery、迁移样例 | [examples/api_result.py](examples/api_result.py)、[examples/provider.py](examples/provider.py)、[examples/celery_task.py](examples/celery_task.py)、[examples/alembic_revision.py](examples/alembic_revision.py) |

## 任务收尾

每次任务结束用两张清单收尾，优先级由用户拍板：

1. **你现在需要做的事**（编号；0 件也要写明 0 件）：`提交` / `验证` / `决策` / `暂不处理`。
2. **顺便发现的事**：计划外问题只登记，不擅自扩大范围。禁止用户让修 A，却自行去修 B、C。

汇报顺序：先写干完了什么（2-3 句）→ 清单一 → 清单二；其余细节放后面。

## 默认不要做的事

- 把参考项目的漫剧创作流程当成新项目的默认业务模板
- 把真实密钥、域名、备案号、主机、账号、合同条款写进模板默认值
- 只起 API 不起 Worker，却指望生成或后台任务会跑完（任务会一直排队）
- 只实现接口和 Worker 函数，不定义状态机、幂等、重试、心跳、失败补偿和前端恢复
- 在规格未更新时先改代码，或只改工作清单不改 `specs/`
- 把泛型仓储、事件总线、命令查询职责分离（CQRS）或四层目录当成默认架构；战略边界写在规格里，代码只守边界
- 把日志当作唯一异常数据源，或认为事后解析日志能恢复未记录的提示词、参数、业务状态和配置快照
- 为了做异常平台第一天就引入 Kafka、数据湖、全量追踪、任意 SQL MCP 或智能体自动修复
- 未经用户明确下令，向 `main` / `dev` 提交、合并或推送
- 把 Cloudflare、Rust、Turnstile、豆包生图 / 生视频技能写成默认依赖；只有新项目真的用到时才调用
