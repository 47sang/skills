# 全局技能如何嵌入这条产物链

> 目录：主链、Git 与质量、知识与学习、运维、按需附近技能、纪律来源。
>
> 不要把全局技能正文整篇贴进脚手架。这里只写「何时调、产出什么、接哪一步」。技能本体仍在 Claude Code 全局技能库。

当前全局库约 40 个技能、11 组（以该库 README 为准）。本脚手架默认依赖的是「规格驱动 + Git / 质量 + 知识 + 运维」；其余多数是附近技能。

## 规格驱动主链（默认每次重要功能都走）

| 顺序 | 技能 | 何时调 | 产出 | 衔接 |
|------|------|--------|------|------|
| 1 | `capture-intent` | 用户说出新想法、还不到写完整规格时 | `specs/NN-*/intent.md` | 产物链起点。只讲为什么和做成什么样 |
| 2 | `spec-driven-implementation` | 启动重要功能，或要让规格随实现演进并入库 | 编排整条链 | 判断是否跳过规格、分配编号、保证规格与代码同步 |
| 3 | `write-product-spec` | 定义用户可见行为 | `PRODUCT.md` | 章节按本脚手架六段式模板落盘，见 [spec-workflow.md](spec-workflow.md) |
| 4 | `write-tech-spec` | 需要实现计划、架构取舍、验证设计时 | `TECH.md` | 先调研现有代码；验证映射到 PRODUCT 的编号行为 |
| 5 | `blind-spot-scan` | 规格写完、动手实现前；或用户提到「盲区」 | 四象限扫描与三个优先问题 | 拦住「未知的已知 / 未知的未知」，确认后再实现 |
| 6 | `implement-specs` | 规格已批准 | 代码 + 测试 + 同提交的规格修订 | 遵守分层、异步任务、`make verify` |
| 7 | `review-and-iterate` | 实现完成后、合入前 | 三路审查与修复 | 对照规格与本脚手架的工程约定 |
| 8 | `create-pr` | 需要正式开拉取请求时 | 拉取请求 | 参考项目也可以只在用户下令后 squash 进 `dev`，不必每次都开 PR |

## Git、评审与代码质量

| 技能 | 何时调 | 产出 | 衔接 |
|------|--------|------|------|
| `git-worktree-parallel` | 多任务并行、子代理互不踩踏、紧急修复不打断当前工作 | 隔离工作目录 | 与 [git-discipline.md](git-discipline.md) 的 worktree 规则一起用 |
| `resolve-merge-conflicts` | 合并、变基、拣选、储藏恢复出现冲突 | 按文件解决冲突 | 先看摘要，再改冲突段 |
| `requesting-code-review` | 重要功能完成后希望对照需求再看一遍 | 评审请求 | 可与 `review-and-iterate` 前后搭配 |
| `review-pr` | 基于已签出的 PR 差异做结构化评审 | `review.json` 一类机器可读结果 | 适合有评审工作流时；日常分支审查不必强行走它 |
| `receiving-code-review` | 收到评审意见、准备改代码前 | 经验证的修改（或有依据的反驳） | 先验证再实现，拒绝表演性认同 |
| `diagnose-ci-failures` | 已启用托管 CI，且拉取请求检查失败 | 日志分类与修复计划 | 参考项目默认无 GitHub Actions；本地失败先看 `make verify` |
| `fix-errors` | 构建、检查或测试失败 | 修复后的代码 | 该技能正文偏向 Rust 工具链。本栈先跑 `make verify` / `make typecheck` / pytest，按报错修；不要把 rustc / clippy 当成默认步骤 |

## 知识沉淀与学习

| 技能 | 何时调 | 产出 | 衔接 |
|------|--------|------|------|
| `knowledge-router` | 会话开始、开发新功能、排障或评审前 | 加载到上下文的项目知识摘要 | 先路由，再动手，避免忘掉已有决策 |
| `knowledge-distill` | 要沉淀概览、技术决策、踩坑、模块约定 | 知识库条目 + 索引 | 新项目跑过一轮脚手架后即可蒸馏 |
| `knowledge-maintain` | 定期校准知识库 | 健康报告 | 默认只报告不改文件 |
| `deep-learn-codebase` | 系统学习一个仓库或框架 | 按主题的教学文档与练习 | 适合研究他人项目；新建项目不必先走它 |
| `distill-essence` | 快速搞懂一个新事物、只萃取抓手 | 可检索的精华条目 | 没时间逐行读源码时用；要改代码仍回主链 |

## 运维

| 技能 | 何时调 | 产出 | 衔接 |
|------|--------|------|------|
| `remote-ops` | 查远程日志、改 Nginx、管 Docker、跑部署或排障 | 在服务器上完成的运维动作 | **只复用动作类别**。禁止把该技能里的服务器拓扑、内网或特定环境、主机名、账号抄进本脚手架或新项目文档。部署约定以 [docker-deploy.md](docker-deploy.md) 为准 |

## 按需附近技能（不是本脚手架默认依赖）

只有新项目真的用到对应技术时才调用，不要写进默认技术栈或标准检查清单：

- **Cloudflare 一组**（`cloudflare`、`wrangler`、`workers-best-practices`、`durable-objects`、`agents-sdk`、`sandbox-sdk`、`turnstile-spin`、Email / One 等）：边缘托管、零信任、Turnstile 人机验证。
- **Rust**（`rust-unit-tests`，以及 `fix-errors` 的 Rust 部分）：本默认栈是 Python + Vue。
- **豆包多模态**（`byted-ark-seedream-skill`、`byted-ark-seedance-skill`）：新项目也做生图 / 生视频时，作为 Provider 实现的参考，不以仓库内封装为准替代官方 API 文档。
- **前端增强**：`motion-craft`（动效系统）、`web-perf`（性能审计）、`answer-me-with-html`（把原理说明做成单页）。
- **注释翻译**：`translate-py-comments`、`translate-source-comments`。
- **技能维护**：需要把本草稿改成可安装技能，或修订结构时，调用 `update-skill`（`name` 可能要改成短横线小写标识符，并同步技能库索引）。

## 从全局 CLAUDE.md 带进本脚手架的纪律

这些不是独立技能，但写代码和写文档时必须遵守，已写入 [SKILL.md](../SKILL.md)：

- 动手前确认全貌与权衡，不默默替用户做选择
- 目标可验证；多步骤带验证点
- 收尾两张清单；禁止 A→B→C 偏航
- 简体中文文档与提交信息；中文排版与连续标记行分隔规则
