"""用户信息相关接口封装。

当前后端用户信息接口复用 `/api/device/info`，因此该模块保留
`UserAPI.get_user_info()` 作为测试用例层更容易理解的业务命名。
"""

import requests

from api.base_api import BaseAPI


class UserAPI(BaseAPI):
    """用户信息接口。"""

    def get_user_info(self) -> requests.Response:
        """查询当前登录用户信息。

        来源脚本：
        - `back-end_api/api_device_info.py`
        - `relogin_refresh/api_device_info.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/device/info`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/device/info",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )
