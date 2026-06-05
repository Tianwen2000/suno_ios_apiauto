"""分享相关接口封装。"""

import requests

from api.base_api import BaseAPI


class ShareAPI(BaseAPI):
    """分享码和分享页音乐信息接口。"""

    def get_share_code(self, share_type: str, item_id: int | str) -> requests.Response:
        """获取分享链接或分享码。

        来源脚本：
        - `back-end_api/share_code.py`
        - `decrypt_signature.py::get_share_code`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/share/code`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        params = {
            "type": share_type,
            "id": item_id,
        }
        return self.get(
            "/share/code",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def get_shared_music_info(self, code: str) -> requests.Response:
        """查询分享页音乐信息。

        来源脚本：
        - `back-end_api/share_music_info.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/share/music/info`
        - 认证方式： 原脚本带token，这里默认也带token
        - 签名要求： 默认签名，签名参数为 `code`
        """
        params = {"code": code}
        return self.get(
            "/share/music/info",
            params=params,
            need_auth=True,
            need_sign=True,
        )

