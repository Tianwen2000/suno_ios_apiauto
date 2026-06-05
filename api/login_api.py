"""登录接口封装。

该模块用于承接常规后台用户名密码登录接口。
Suno 应用当前主流程使用 `DeviceAPI.verify_device()` 获取 JWT。
"""

import requests

from api.base_api import BaseAPI


class LoginAPI(BaseAPI):
    """通用用户名密码登录接口。"""

    def login(self, username: str, password: str) -> requests.Response:
        """用户名密码登录。

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/login`
        - 认证方式： 不需要token
        - 签名要求： 默认不签名
        """
        return self.post(
            "/api/login",
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            need_auth=False,
            need_sign=False,
        )
