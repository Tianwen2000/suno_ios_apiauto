"""优惠码相关接口封装。"""

import requests

from api.base_api import BaseAPI


class PromoAPI(BaseAPI):
    """促销码、订阅商品优惠码接口。"""

    def get_promo_code(self, product_id: str = "week_vip_sub") -> requests.Response:
        """查询商品优惠码。

        来源脚本：
        - `back-end_api/api_promo_code.py`
        - `back-end_api_needdecrypt/de_api_promo_code.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/promo/code`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature，签名参数为 `product_id`
        """
        params = {"product_id": product_id}
        return self.get(
            "/api/promo/code",
            params=params,
            need_auth=True,
            need_sign=True,
        )

