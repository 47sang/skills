"""AI / 外部供应商防腐层样例。

这是按项目约定改写的样例模板，不是从仓库原文拷贝。
依据：参考项目 specs/03-AI服务抽象层 PRODUCT.md / TECH.md。

约定摘要：
- 业务代码只 import 抽象基类与工厂，不 import 具体供应商，源码中不出现供应商名
- 四个能力抽象（LLM / Image / Video / TTS）共享 health_check 与 close
- 工厂按优先级选中一家后，本次调用不重试、不自动切备
- 失败分成 TransientError / NonRetryableError / PermanentError；
  分类只决定文案与是否停用密钥，不触发自动重试
- 方法签名以规格已写清的工厂 / Provider 形态为准，未在规格里出现的字段不要发明成「仓库原接口」
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal


class ProviderError(Exception):
    """Provider 层异常根类型。"""


class TransientError(ProviderError):
    """瞬时：超时、5xx、限流等。任务失败，不自动重试，不停用密钥。"""


class NonRetryableError(ProviderError):
    """业务侧：4xx、内容安全、欠费等。任务失败，不停用密钥。"""


class PermanentError(ProviderError):
    """密钥无效或被封禁。任务失败，并将该密钥标记为停用。"""


@dataclass(frozen=True, slots=True)
class ProviderHealthStatus:
    status: Literal["ok", "degraded", "error"]
    latency_ms: int | None = None
    error_message: str | None = None


class BaseProvider(ABC):
    """四个能力抽象的最小公共方法。"""

    @abstractmethod
    async def health_check(self) -> ProviderHealthStatus:
        """最小成本探测，尽量避开业务配额路径。"""

    @abstractmethod
    async def close(self) -> None:
        """释放底层 HTTP 客户端等资源。"""


class LLMProvider(BaseProvider):
    @abstractmethod
    async def complete_llm(
        self,
        messages: list[dict[str, object]],
        *,
        model: str | None = None,
        response_format: dict[str, object] | None = None,
    ) -> str:
        """对话补全。response_format 为 OpenAI 风格可选参数，None 时不放进请求体。"""


class ImageProvider(BaseProvider):
    @abstractmethod
    async def generate(
        self,
        desc: str,
        ref_urls: list[str] | None = None,
        **kwargs: object,
    ) -> dict[str, object]:
        """同步生图。返回至少包含 url 等产物字段；不含计费或版本号。"""


class VideoProvider(BaseProvider):
    @abstractmethod
    async def submit(
        self,
        prompt: str,
        refs: list[str] | None = None,
        **kwargs: object,
    ) -> dict[str, object]:
        """提交异步视频任务，返回供应商任务凭证。业务方不得自己起轮询循环。"""

    @abstractmethod
    async def poll(self, provider_task_id: str) -> dict[str, object]:
        """查询任务结果。"""


class TTSProvider(BaseProvider):
    @abstractmethod
    async def generate_voice(self, text: str, voice_id: str) -> bytes:
        """按已有音色合成。"""

    async def clone_voice(self, audio_url: str) -> str:
        """可选：从样本克隆，返回 voice_id。默认不支持。"""
        raise NonRetryableError("当前供应商不支持音色克隆")


# 工厂职责（实现时单独成模块，这里只记录约定）：
# 1. 以 vendor → 能力 → Provider 类的注册表分发，避免长 if/else
# 2. select() 按 priority ASC、仅 is_active=true 取一家，同优先级再按创建时间
# 3. 单次调用只请求这一家；任何错误都抛给调用方
# 4. 模型参数、单价、额外请求字段从目录表读取，不在代码里写死模型字典
# 5. 密钥明文不得进入日志或 API 响应；对外最多掩码到末几位
