# 默认技术栈与选型理由

> 目录：本节按后端、前端、数据与存储、可选能力、环境变量分类展开。数字与包名以参考项目当前约定为准，不把已废弃的默认项（本地 MinIO）写回去。

本栈服务「API + 工作台 / 管理后台 + 长耗时生成或后台任务」这一类全栈应用。换栈须用户拍板，不要默默改。

## 后端

| 选型 | 理由（参考项目已锁定） |
|------|------------------------|
| Python 3.14 | 版本钉死在 `.python-version` 与基础镜像，避免本机与镜像漂移；可用现代标准库类型注解 |
| FastAPI（异步） | 异步 HTTP、OpenAPI、依赖注入；与 SQLAlchemy 2 异步会话同一事件循环 |
| SQLAlchemy 2.x 异步 + asyncpg | 官方 2.0 风格；不引入 Flask / Django / SQLModel |
| Alembic | 迁移与代码同行；新字段必须有 `server_default` 或 `nullable=True` |
| Celery（prefork）+ Beat + Redis broker | Worker 消费生成与后台任务；Beat 是唯一定时调度器，不把对账、结算挂在 FastAPI 进程内循环 |
| LangGraph | 多步骤 AI 工作流编排；节点只认 Provider 抽象与工厂 |
| Pydantic v2 + pydantic-settings | 请求 / 响应校验与统一配置；环境变量进 `Settings` |
| uv | `pyproject.toml` 声明依赖，`uv.lock` 锁定；生产镜像 `uv sync --frozen` |
| httpx、loguru、PyJWT、cryptography、aioboto3 | HTTP 客户端、唯一日志口、JWT、支付凭证加密、S3 兼容存储 |

dev 依赖默认含 pytest、pytest-asyncio、pytest-xdist、pyright。包索引可按团队习惯指向国内镜像。

## 前端

| 选型 | 理由 |
|------|------|
| Vue 3（Composition API + `<script setup>`）+ TypeScript | 参考项目默认；单文件组件利于复用 |
| Vite + Vue Router + Pinia | 开发服务器快；路由守卫与懒加载；官方推荐状态库 |
| naive-ui + Tailwind CSS | 组件齐全、TypeScript 友好；样式用 CSS 变量承接设计令牌 |
| pnpm | 前端包管理；构建脚本先 `vue-tsc` 再 `vite build` |
| Vitest + jsdom + Vue Test Utils | 前端测试进 `make verify` 的 L0 |

开发服务器默认 `http://localhost:5173`，把 `/api` 与 `/ws` 代理到 `http://localhost:8000`，以便 Refresh Token 的 `httpOnly` Cookie 同源下发。不要把具体业务域名写进模板的 `allowedHosts`。

可复用的界面原则（不要照搬某个产品的页面）：流程化、状态可见、长任务有进度与失败重试、生成结果可逆（可重来或可手改）、渐进披露。设计令牌用 CSS 变量管理；具体色板由新项目自己定。

## 数据、缓存与对象存储

| 选型 | 理由 |
|------|------|
| PostgreSQL 18（官方 alpine 镜像） | 主库；开发与生产版本一致 |
| Redis 7（alpine） | 缓存、限流、Celery broker、会话黑名单；`maxmemory-policy=allkeys-lru`；生产开 AOF |
| 对象存储：S3 兼容（云 TOS / OSS） | **2026-10-28 起不再默认本地 MinIO**。开发也直连云端，或用 `STORAGE_BACKEND=local` 落盘做降级 / 单测 |
| 签名 | 默认 S3 v4；部分 OSS 兼容口须用 S3 v2 签名，用配置项切换，不要写死 |

存储封装落在 `app/services/storage/`，不要塞进 `app/core/`。密钥与明文 URL 不进日志、不进响应体。

## 可选能力（默认不装，用到再加）

- **微信小程序**：独立 `miniprogram/` 工程；登录与支付按该项目规格另写，不作为脚手架必选项。
- **MCP 三件套**（智能体自查）：查任务、只读查库、浏览器截图。只在本地开发会话加载；只读 SQL 须有写操作黑名单；浏览器工具仅 `APP_ENV=development`。异常较多或需要智能体排障时，增加 `list_errors`、`get_error`、`get_task_diagnosis` 等白名单只读工具，规范见 [error-evidence-and-agent-ops.md](error-evidence-and-agent-ops.md)。
- **AI 网关双模式**：`AI_CHANNEL_MODE=direct|gateway`。直连供应商或经统一网关；运行时路由由表数据驱动，改环境变量不会自动改已播种的密钥行。
- **ffmpeg / ffprobe**：仅当产品要处理音视频时打进基础镜像，且必须成对安装。纯文本 / 图片项目 不要当默认依赖。
- **支付**：渠道凭证用 `ENCRYPT_KEY`（32 字节）做 AES-256-GCM 加密后入库；环境变量只作回退。模板里只保留变量名。

## 后端分层（必须守住）

总纲是借战略领域驱动的「边界与语言」，不借战术上的「目录与仪式」。理由、优缺点和开工检查项见 [methodology.md](methodology.md)。

路由薄、业务在服务层、Worker 只做适配。跨模块只调用对方 service 的公开函数；他模块模型只读；`app/core/` 与 `app/providers/` 不反向依赖业务。不引入泛型仓储、事件总线、命令查询职责分离（CQRS）、四层目录仪式。涉及资金、账本、状态机的局部才按聚合严格写，其余按普通增删改查写。

| 层 | 路径 | 职责 |
|----|------|------|
| 路由 | `app/api/v1/` | 端点、鉴权依赖、组装 `ApiResult` |
| Schema | `app/schemas/` | Pydantic 出入参；含统一响应 |
| 模型 | `app/models/` | SQLAlchemy ORM |
| 服务 | `app/services/` | 业务逻辑与事务边界 |
| Provider | `app/providers/` | AI 或外部供应商防腐层 |
| Graph | `app/graphs/` | LangGraph 编排 |
| Worker | `app/workers/` | Celery 任务与可选异步执行器 |
| 提示词 / 种子 | `app/prompts/`、`app/seeds/` | 可运营配置与启动补种 |
| 配置 | `app/config.py` | pydantic-settings，启动期校验必填项 |

生成与长任务一律异步。只起 API 不起 Worker，任务会一直停在排队。高频短 IO（如批量生图）可另用纯异步执行器；重编排流水线走 Celery prefork；对账 / 清理走 Beat。

## HTTP 与鉴权约定

- 业务接口统一 `ApiResult`：`code` / `msg` / `data`。**HTTP 状态码恒为 200**，前端只判断 `code !== 0`。错误码收口在一个 `ErrorCode` 类，禁止魔法数字散落。样例见 [examples/api_result.py](../examples/api_result.py)。
- 健康检查：`GET /api/health`。
- 业务 API 前缀：`/api/v1/`。
- 参考认证形态（可按产品改）：JWT HS256，Access 与 Refresh 分 TTL；Access 放内存，Refresh 走 `httpOnly` Cookie。开发环境可用固定验证码，**生产必须自动关闭**。
- 日志唯一出口是 loguru，带 `trace_id`；Celery 经任务 headers 透传。5xx 响应只给 `trace_id`，不泄露堆栈、SQL 或密钥。
- 日志不能替代结构化错误事件。接口、任务和外部依赖必须在系统边界记录可查询的错误证据；日志扫描只做兜底。字段、工具和验收见 [error-evidence-and-agent-ops.md](error-evidence-and-agent-ops.md)。
- 长任务必须同时实现状态机、幂等、重试分类、心跳、僵尸扫描、前端恢复和失败补偿，见 [api-and-task-reliability.md](api-and-task-reliability.md)。
- Provider、计费、支付和对象存储按能力启用，见 [provider-billing-storage.md](provider-billing-storage.md)；AI 提示词、版本和资产治理见 [ai-content-reliability.md](ai-content-reliability.md)；管理审计和交付验证见 [admin-governance-and-delivery.md](admin-governance-and-delivery.md)。

## 环境变量分类（只写名字，不写实值）

必填项缺失则进程以非零状态退出。完整清单放新项目自己的 `.env.example`。

| 分类 | 典型变量名 | 说明 |
|------|-----------|------|
| 应用 | `APP_ENV`、`CORS_ORIGINS`、`LOG_LEVEL` | `production` 关闭开发后门；CORS 禁 `*` |
| 数据库 / 缓存 | `DATABASE_URL`、`REDIS_URL` | 异步库用 `postgresql+asyncpg://` |
| 鉴权 | `JWT_SECRET_KEY`、`JWT_ALGORITHM`、TTL | 密钥须足够长的强随机 |
| 加密 | `ENCRYPT_KEY` | 仅支付类凭证；恰好 32 字节 |
| 对象存储 | `STORAGE_BACKEND`、`TOS_ACCESS_KEY`、`TOS_SECRET_KEY`、`TOS_ENDPOINT`、`TOS_BUCKET`、`TOS_REGION`、`TOS_PUBLIC_BASE_URL` | S3 兼容；公开基址生产换 CDN 或存储域名 |
| AI 渠道 | `AI_CHANNEL_MODE`、供应商与网关的 `*_BASE_URL` / `*_API_KEY`、默认模型名 | 密钥不进 Git、不进日志 |
| 短信 / 支付 / 小程序 | 以产品前缀分组（如 `SMS_`、`WECHAT_`） | 只在选用该能力时出现；模板留空 |

修改 `.env` 后必须重启进程。本地示例库名、用户名用通用占位（如 `app`），不要沿用参考项目的业务库名。
