"""统一 API 响应与错误码样例。

这是按项目约定改写的样例模板，不是从仓库原文拷贝。
依据：参考项目 specs/01-基础设施与项目骨架/TECH.md「统一 API 响应格式」。

约定摘要：
- 所有业务 HTTP 接口返回 ApiResult，HTTP 状态码恒为 200，前端只判断 code
- 错误码为 4 位数字：千位=模块，后三位=序号；全部收敛在 ErrorCode，禁止魔法数字
- 业务层 raise ApiException，由全局处理器转换成 ApiResult
- 5xx 不向客户端泄露堆栈 / SQL / 密钥，只提供 trace_id
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResult(BaseModel, Generic[T]):
    """统一 API 响应结构。

    - code=0 且 msg="success" → 成功，data 为业务数据
    - code=1xxx~6xxx → 各模块错误，data 一般为 None，可携带可恢复上下文
    - code=9xxx → 通用兜底
    """

    code: int
    msg: str
    data: T | None


class ErrorCode:
    """全站错误码清单。新增时先改这里，再在调用方使用常量。"""

    SUCCESS = 0

    # ── 认证 / 授权（1xxx）──
    AUTH_FAILED = 1001
    MISSING_CREDENTIAL = 1002
    INVALID_TOKEN = 1003

    # ── 按业务模块自行划分 2xxx–5xxx ──
    # 参考项目曾用：2xxx 项目、3xxx 资产、4xxx 生成任务、5xxx 订单支付。
    # 新项目按自己的限界上下文划分，不要照搬无关业务码。
    RESOURCE_NOT_FOUND = 2001
    RESOURCE_FORBIDDEN = 2002

    # ── 系统 / 基础设施（6xxx）──
    DB_ERROR = 6001
    STORAGE_ERROR = 6002
    PROVIDER_UNAVAILABLE = 6003

    # ── 通用兜底（9xxx）──
    INTERNAL_ERROR = 9000
    BAD_REQUEST = 9001
    PARSE_ERROR = 9002
    FORBIDDEN = 9003
    RATE_LIMITED = 9004


class ApiException(Exception):
    """业务异常。只携带 code / msg，由异常处理器统一包装。"""

    def __init__(self, code: int, msg: str, data: object | None = None):
        self.code = code
        self.msg = msg
        self.data = data
        super().__init__(msg)


def ok(data: T | None = None, msg: str = "success") -> ApiResult[T]:
    return ApiResult(code=ErrorCode.SUCCESS, msg=msg, data=data)


def fail(code: int, msg: str, data: object | None = None) -> ApiResult[object]:
    return ApiResult(code=code, msg=msg, data=data)


# 处理器映射（注册在应用入口，这里只展示约定，不是完整 FastAPI 应用）：
# - ApiException → 透传 code / msg / data
# - RequestValidationError → BAD_REQUEST(9001)
# - HTTPException → 按状态码映射到已有 ErrorCode（如 401→1002，403→9003）
# - 其它 Exception → INTERNAL_ERROR(9000) + data.trace_id，同时 logger.exception
#
# 前端约定：if (res.code !== 0) 报错；可恢复上下文只从 res.data 取
# （例如 RATE_LIMITED 的 retry_after）。
