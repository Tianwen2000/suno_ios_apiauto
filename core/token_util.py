"""token 缓存和刷新工具。

该模块用于避免每条用例重复登录，同时在 JWT 即将过期或接口返回 401 时
触发刷新逻辑。刷新动作由业务层注入，例如 `DeviceAPI.get_authorization`。
"""

import base64
import json
import time
from collections.abc import Callable


class TokenManager:
    """session 共用的 token 管理器。"""

    def __init__(
        self,
        initial_token: str = "",
        refresh_func: Callable[[], str] | None = None,
        expire_buffer_seconds: int = 60,
    ) -> None:
        """初始化 token 管理器。"""
        self._token = initial_token
        self._refresh_func = refresh_func
        self._expire_buffer_seconds = expire_buffer_seconds

    @property
    def token(self) -> str:
        """返回当前缓存 token。"""
        return self._token

    def set_refresh_func(self, refresh_func: Callable[[], str]) -> None:
        """设置 token 刷新函数。"""
        self._refresh_func = refresh_func

    def set_token(self, token: str) -> None:
        """手动写入 token，常用于调试或外部注入。"""
        self._token = token

    def clear(self) -> None:
        """清空当前 token。"""
        self._token = ""

    def get_token(self, force_refresh: bool = False) -> str:
        """获取可用 token。

        force_refresh=True 时会强制调用刷新函数。
        """
        if force_refresh or not self._token or self.is_expired():
            if not self._refresh_func:
                return self._token
            self._token = self._refresh_func()
        return self._token

    def is_expired(self) -> bool:
        """判断 JWT 是否已过期或即将过期。"""
        if not self._token or "." not in self._token:
            return False

        try:
            # JWT 第二段是 payload，包含 exp 字段。
            payload = self._token.split(".")[1]
            payload += "=" * (-len(payload) % 4)
            decoded = base64.urlsafe_b64decode(payload.encode("utf-8"))
            exp = json.loads(decoded).get("exp")
            if not exp:
                return False
            return int(exp) <= int(time.time()) + self._expire_buffer_seconds
        except Exception:
            return False
