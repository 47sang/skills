# 仓库骨架、Makefile 与本地启动

> 目录：顶层目录、后端 / 前端结构、Makefile、本地启动、忽略规则。

## 顶层目录

```text
.
├── backend/              # FastAPI + Celery + LangGraph + Alembic
├── frontend/             # Vue 3 + Vite + naive-ui + Tailwind
├── specs/                # 功能规格（唯一主源），按 01-描述 / 02-描述 编号
├── docs/                 # 调研、领域知识、运维手册（不是主源）
├── scripts/              # 部署、环境、验证、冒烟
├── mcp/                  # 可选：智能体自查 MCP
├── miniprogram/          # 可选：微信小程序
├── contracts/            # 合同与合规材料（本地保留，不进 Git）
├── Makefile              # 开发命令入口（make help）
├── CLAUDE.md             # 项目级智能体手册（从本脚手架缩写）
├── .gitignore
└── .dockerignore
```

不要把参考项目早期遗留的本地网关目录、日期工作目录或提示词 skill 当成新项目的默认结构。

后端建议：

```text
backend/
├── app/
│   ├── api/v1/           # 按模块分路由
│   ├── schemas/
│   ├── models/
│   ├── services/
│   ├── providers/
│   ├── graphs/
│   ├── workers/          # celery_app、tasks/、可选 async_worker
│   ├── prompts/
│   ├── seeds/
│   ├── core/             # ApiResult、日志、追踪、加密、限流
│   ├── config.py
│   └── main.py
├── alembic/versions/
├── alembic.ini
├── tests/                # unit / integration；连库用例打 integration 标记
├── docker/
│   ├── Dockerfile.base   # 依赖层；源码不打进镜像
│   └── nginx.conf
├── docker-compose.dev.yml
├── docker-compose.server.yml
├── pyproject.toml
├── uv.lock
└── .env.example
```

前端建议：`src/views/`、`src/stores/`、`src/components/`、`src/router/`、`src/styles/`。管理后台与用户端页面分开，避免一套布局硬套两种角色。

## Makefile 最小集合

根目录 Makefile 作为唯一入口，避免文档里散落不同启动方式。建议目标：

| 目标 | 作用 |
|------|------|
| `make run` | 启动 API（热重载） |
| `make worker` | 启动 Celery Worker（prefork） |
| `make dev` | 提示用两个终端分别跑 `run` 与 `worker` |
| `make migrate` | `alembic upgrade head` |
| `make makemigration msg="..."` | 自动生成迁移，生成后必须审查 diff |
| `make seed` | 幂等补种 |
| `make test` / `make test-fast` / `make test-file f=路径` | 全量 / 快档 / 单文件 |
| `make typecheck` | 后端 pyright；前端检查走 verify 的 L0 |
| `make verify` | 提交前：L0 类型检查 + L1 单测快档 |
| `make check` | 合入 `dev` 前：类型检查 + 全部测试（含连库） |
| `make env-up` / `make env-down` | 拉起 / 停止本机数据服务 |
| `make clean` | 清理 Python 缓存 |

参考项目还把 verify 分成 L2 集成、L3 冒烟，并用 worktree 派生隔离库。新项目可先实现快档与全量两档，再按需加分级。

快档必须在「无 Postgres、无 Redis、无真实 AI 凭据、无对象存储」下全绿。连库用例一律打 `pytest.mark.integration`。

## 本地启动

前置：安装 uv、pnpm、Docker。

```bash
# 数据服务（仅 PostgreSQL + Redis）
cd backend && docker compose -f docker-compose.dev.yml up -d postgres redis

# 首次：安装依赖并迁移
cd backend && uv sync && cd .. && make migrate

# 终端 1：API
make run

# 终端 2：Worker（生成 / 后台任务必需）
make worker

# 前端
cd frontend && pnpm install && pnpm run dev
```

启动后常用地址（本机默认，可改端口）：

- 前端开发服务器：`http://localhost:5173`
- API：`http://localhost:8000`
- OpenAPI：`http://localhost:8000/docs`
- 健康检查：`http://localhost:8000/api/health`

应用启动时做幂等补种（缺什么补什么）；提示词一类配置可用版本号覆盖未被人工改过的行，不必清表。需要一键重置开发库时提供明确的破坏性命令，并先警告再执行。

开发 compose 不要把 API 打进容器：本机 `uv run` / `make run` 热重载更顺手。生产才用基础镜像 + 源码只读挂载。

若用 worktree 并行开发：每个 worktree 派生独立数据库名，不要共用开发库互相踩踏；工作区路径必须钉在 worktree 内。详见全局技能 `git-worktree-parallel`。

## 忽略规则（原则）

`.gitignore` 至少排除：依赖目录与虚拟环境、构建产物、日志、`.env` 与密钥文件（保留 `.env.example`）、`contracts/`、编辑器目录、worktree 与本地运行 PID / 日志目录。

`.dockerignore` 把构建上下文裁到基础镜像真正需要的文件（如 `pyproject.toml`、`uv.lock`）。前端、docs、specs、tests、`.git`、虚拟环境不要打进后端镜像上下文。

## 新项目根目录 CLAUDE.md 应写清的事

把本脚手架缩成项目手册，至少包括：一句话定位、规格产物链、Git 三铁律、技术栈与分层、本地命令、部署入口、文档阅读顺序。写的时候用当前事实，不要复制参考项目里已经过时的模块总数或「默认 MinIO」表述。
