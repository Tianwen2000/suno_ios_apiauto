"""系统设置相关接口封装。"""

import requests

from api.base_api import BaseAPI


class SettingAPI(BaseAPI):
    """设置中心接口。"""

    def get_setting_info(self) -> requests.Response:
        """查询系统设置信息。

        来源脚本：
        - `back-end_api/api_setting_info.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/setting/info`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/setting/info",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

