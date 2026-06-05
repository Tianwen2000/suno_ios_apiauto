"""静态资源访问接口封装。"""

import requests

from api.base_api import BaseAPI


class AssetAPI(BaseAPI):
    """assets_media 静态资源接口。"""

    def get_asset_media(self, media_type: str, filename: str) -> requests.Response:
        """获取静态媒体资源。

        来源脚本：
        - `back-end_api/assets_media_type_name.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/assets_media/{media_type}/{filename}`
        - 认证方式： 原脚本带token
        - 签名要求： 默认不签名，静态资源通常不参与业务签名
        """
        return self.get(
            f"/assets_media/{media_type}/{filename}",
            need_auth=True,
            need_sign=False,
        )

