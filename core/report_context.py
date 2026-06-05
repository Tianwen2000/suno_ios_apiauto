"""测试报告上下文记录工具。

该模块只负责记录当前 pytest 用例执行过程中发生过的 API 调用摘要。
完整请求、headers、payload 和 response body 仍然由日志模块写入 logs。
"""

from __future__ import annotations

from contextvars import ContextVar
from typing import Any
from urllib.parse import urlsplit


# 使用 ContextVar 保存当前用例的 API 调用列表，避免不同用例之间串数据。
_API_CALLS: ContextVar[list[dict[str, Any]] | None] = ContextVar(
    "api_calls",
    default=None,
)


def reset_api_calls() -> None:
    """在每条用例开始前清空 API 调用记录。"""
    _API_CALLS.set([])


def get_api_calls() -> list[dict[str, Any]]:
    """获取当前用例已经记录的 API 调用摘要。"""
    return list(_API_CALLS.get() or [])


def record_api_call(
    *,
    method: str,
    url: str,
    status: int | str,
    elapsed_ms: float | None = None,
    response_msg: str = "",
    error: str = "",
) -> None:
    """记录一条 API 调用摘要。

    参数说明：
    - method：HTTP 请求方法，例如 GET、POST。
    - url：完整请求 URL，报告里会展示 path，完整 URL 仍在日志里。
    - status：HTTP 状态码；请求异常时记录为“异常”。
    - elapsed_ms：本次 API 请求耗时，单位毫秒。
    - response_msg：response JSON 中的 msg 字段。
    - error：请求异常时的错误摘要。
    """
    calls = _API_CALLS.get()
    if calls is None:
        # 非 pytest 用例上下文中调用 BaseAPI 时，不写入报告上下文。
        return

    calls.append(
        {
            "method": method.upper(),
            "path": _build_display_path(url),
            "status": str(status),
            "elapsed_ms": elapsed_ms,
            "response_msg": response_msg,
            "error": error,
        }
    )


def update_last_api_call_msg(response_msg: str) -> None:
    """更新最近一次 API 调用的 response msg。

    加密接口通常要等业务 API 方法解密后才能拿到 msg，所以提供这个补写入口。
    """
    calls = _API_CALLS.get()
    if not calls:
        return

    calls[-1]["response_msg"] = response_msg


def _build_display_path(url: str) -> str:
    """将完整 URL 转成报告中更易读的 path。"""
    parsed = urlsplit(url)
    path = parsed.path or "/"
    if parsed.query:
        return f"{path}?{parsed.query}"
    return path
