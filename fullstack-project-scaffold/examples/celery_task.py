"""Celery 任务适配器样例。

这是按项目约定改写的样例模板，不是从仓库原文拷贝。
依据：参考项目 specs/01 PRODUCT.md / TECH.md（任务注册、重试边界、trace_id 透传），
以及 specs/03 对生成类任务「失败即标失败、由用户手动重试」的约定。

约定摘要：
- app/workers/ 只做适配：解参、调用 service、更新任务状态，不写业务逻辑
- 业务代码不 import app.workers（任务只能由 API 或 Beat 发起）
- 生成类任务：Provider 失败即 failed，不做任务级自动重试，避免重复调用与重复冻结
- 幂等系统任务（对账、结算、清理）：可设有限次自动重试（规格示例为 3 次）
- Worker 使用 prefork；只起 API 不起 Worker，任务会一直排队
- trace_id 经任务 headers 注入，在 worker 端恢复到上下文变量
"""

from __future__ import annotations

from typing import Any

from celery import shared_task
from loguru import logger

# 实际项目中从应用包导入，例如：
# from app.workers.celery_app import celery_app
# from app.services.example import run_example_job, mark_job_failed


@shared_task(name="example.system_reconcile")
def system_reconcile() -> str:
    """幂等系统任务示例：可由 Beat 每分钟调度。

    具体 autoretry_for / bind / max_retries 按该任务规格填写。
    规格示例：失败自动重试 3 次。任务函数里只调用 service。
    """
    # result = run_reconcile()
    logger.info("对账任务执行完毕")
    return "ok"


@shared_task(name="example.generation_job")
def generation_job(task_id: str) -> None:
    """生成类任务示例：无任务级自动重试。

    调用链：API 创建任务行并入队 → Worker 调 service → service 经工厂调用 Provider。
    Provider 抛出的三类错误在 service 层转换成任务 failed，并按计费规格解冻；
    用户从界面手动重试。不要在这里套 max_retries 把同一笔生成打多遍。
    """
    try:
        # run_generation(task_id)
        logger.info("生成任务完成 task_id={}", task_id)
    except Exception:
        logger.exception("生成任务失败 task_id={}", task_id)
        # mark_job_failed(task_id, reason=...)
        # 不要重新 raise 指望 Celery 自动再跑一遍（除非规格明确要求）。
        return


def send_generation(task_id: str, *, trace_id: str | None = None) -> Any:
    """派发出入口示意：由 API / service 调用，而不是业务层直接碰 Worker 实现。

    参考项目把 headers 注入放在 before_task_publish，并在派发函数里再显式带一次
    trace_id 作为双保险。键名在追踪模块里收敛成常量。
    """
    headers = {"trace_id": trace_id} if trace_id else None
    return generation_job.apply_async(args=[task_id], headers=headers)


# Beat 调度项在 celery_app 的 beat_schedule 里注册，不要用 FastAPI lifespan
# 循环承担对账 / 结算。lifespan 只允许「丢失也无妨」的非关键清理，并在注释中声明。
