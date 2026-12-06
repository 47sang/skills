# Docker 与线上部署

> 目录：架构原则、镜像与编排、部署命令、Nginx、证书与域名、健康门禁、回滚与运维动作、常见坑。本文只写可复用约定，不写具体主机、IP、账号或域名。

## 架构原则

采用「基础镜像一次上传 + 源码 rsync 增量同步」：

- 依赖层（Python 运行时、`uv.lock` 里的包、可选的成对 ffmpeg / ffprobe）打进 `*-base:latest` 镜像，源码**不打进镜像**。
- 业务代码、Alembic、前端构建产物通过 rsync 同步到服务器，容器把源码**只读挂载**进去。
- 日常改业务代码只需 `update`（约数十秒）；改了 `pyproject.toml` 或必须打进镜像的二进制，才重新 `init` 构建并上传基础镜像。

生产数据与配置建议集中在独立数据根目录（参考项目用 `/data/`，新项目可沿用或另定，但要在运维文档里写死）：

```text
<data-root>/
├── app/                    # .env、backend 源码、compose、nginx 配置
├── postgres/  redis/       # 数据持久化
├── frontend-dist/          # 前端构建产物，Nginx 只读挂载
├── logs/                   # 应用日志（多容器可共写，注意轮转竞态）
├── nginx/logs/
└── backups/
```

PostgreSQL 不要对公网暴露端口。需要用图形工具连库时，经 SSH 隧道转到容器网络地址；密码只放服务器上的环境文件，不写进仓库或脚手架。

## 本地与生产编排要分开

- **开发**：`docker-compose.dev.yml` 只跑 PostgreSQL 18 与 Redis 7，带 healthcheck；API / Worker 在本机进程跑。
- **生产**：`docker-compose.server.yml` 分离 `postgres` / `redis` / `app` / `nginx` / `worker` / `beat`；若有高频 IO 任务再加 `async-worker`。
- 数据服务 `restart: always`；应用容器 `restart: unless-stopped`。
- 用 `depends_on` + `condition: service_healthy` 等待依赖，不要 `sleep` 碰运气。
- YAML 锚点消除 app / worker / beat 的重复卷与环境配置。
- 为每个应用容器设 `mem_limit`，避免单个进程把宿主打到全局内存不足。具体额度按机器内存测定，不要照抄另一台机器的数字。
- Redis 生产建议限制内存并开启 AOF；开发可更保守。

基础镜像用多阶段构建：`python:3.14-slim` 构建依赖后拷到运行阶段，`uv sync --frozen --no-dev`。构建上下文靠 `.dockerignore` 裁剪。

## 部署入口

服务器首次先跑初始化脚本（安装 Docker、建目录、备份定时任务等），再在开发机执行：

```bash
scripts/deploy.sh init              # 首次：构建并上传基础镜像、同步代码、启动、迁移、健康门禁
scripts/deploy.sh update            # 日常：rsync + 前端构建 + 迁移 + 重建应用容器
scripts/deploy.sh update --no-fe    # 跳过前端构建
scripts/deploy.sh ps                # 服务状态
scripts/deploy.sh logs app          # 实时日志（可换成 worker / beat / nginx）
scripts/smoke.sh                    # 本地或任意 CI：起数据服务 → 等健康 → 跑集成测试 → 按规则拆栈
```

`init` 典型步骤（耗时大约数到十分钟，视网络而定）：检查 Docker / rsync / SSH → 构建基础镜像并上传 → 上传 compose 与 Nginx 配置 → rsync 源码并构建前端 → 启动并等待健康 → 迁移 → 验证。

`update` 典型步骤（大约数十秒）：同步生产环境文件、后端源码与迁移、Nginx / compose、前端 `dist` → 服务器执行 `alembic upgrade head` → 强制重建 app / worker / beat（及异步 Worker，如有）。

种子数据在 **app 进程启动** 时补种，部署脚本通常没有单独的 seed 步骤。只跑 `init` 且容器未被重建时，可能出现「迁移已执行、新种子未写入」。已有环境要补种，应强制重建 app 容器。

前置条件写成通用清单即可：SSH 别名与免密、本机 Docker、服务器已初始化、本地生产环境文件已准备（由脚本上传，不进 Git）。

## Nginx 可复用约定

- 静态前端 + `/api/` 反代到应用；WebSocket / SSE 单独 `location`，关闭缓冲并加大超时，避免被普通 API 限流误伤。
- 不要用会在启动时缓存 DNS 的 `upstream` 块指向容器名；用 Docker 内置解析器加变量形式的 `proxy_pass`，以免容器重启换 IP 后一直 502。
- 网关层按 IP 对 `/api/` 限流；具体阈值按产品调整。
- JSON 访问日志，便于收集。
- `client_max_body_size` 按实际上传需求设。
- 日常 `update` **默认不重启 Nginx**。改了配置再单独校验并重载 / 重启。

## 证书与域名（流程，不含具体站点）

- 证书必须签发在「域名解析所指向的公网机器」上，用 HTTP-01 一类公网可达的校验；签发在解析不到的内网机会失败。
- 80 端口全站跳转到 443；证书到期自动续期（如 Let's Encrypt 定时器）。
- 应用容器可继续只听内部 HTTP，由入口机做 TLS 终止。未备案、未拿到证书前，不要把 HTTPS 配置当成已启用的默认值。
- 脚手架和示例配置里不要填写真实域名或备案号。

## 健康门禁与回滚

参考项目约定：`init` 结束时，容器不得为 unhealthy，且前端入口、`/api/health`（以及若存在的网关）探测必须成功，任一失败则整个部署失败。`update` 后服务可能仍在启动，健康检查只警告、不直接判失败——这是刻意差异，新项目若改成同样严格，需要明确写出来。

「部署完成」的标志是健康检查全绿，而不是脚本打印了成功字样。

回滚：先在本地回到目标版本，再 `update`。数据库迁移回滚必须单独评估，尤其是已经写过数据的变更；不要假设 `git revert` 能安全带走迁移文件。备份目录与定时备份脚本在初始化时就应就位。

改环境变量：改本地生产环境文件，下次 `update` 同步后重建容器。只改服务器上的 `.env` 容易和本地分叉。

## 运维动作类别（调用 remote-ops 时用这些，不要抄服务器清单）

- 查看容器状态与日志
- 校验并重载 Nginx
- 重启单个或全部应用容器
- 跑部署脚本或手动迁移
- 磁盘 / 内存巡检，不健康容器按预定策略处理
- 经隧道做只读排障（生产写操作保持克制）

把主机名、内网拓扑、账号写进新项目文档或本脚手架，一律视为错误。

## 常见坑（从参考项目的工程惯例抽出）

- 改了依赖却只跑 `update`：容器里没有新包，必须重建并上传基础镜像。
- 健康检查用 `sleep` 或启动期缓存的上游 IP。
- 多容器共写同一日志路径，午夜轮转可能竞态删除；压缩或删除时要容忍「文件已被别的进程处理」。
- Celery prefork 子进程里，日志队列线程不会继承，需要在子进程初始化时重建日志。
- 冒烟脚本若发现本机开发栈已在跑，不要 `down -v` 把开发数据卷删掉。
