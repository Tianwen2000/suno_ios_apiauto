"""充值和支付相关接口封装。"""

import json
from typing import Any

import requests

from api.base_api import BaseAPI
from core.signature_util import encrypt_data, sort_map


class RechargeAPI(BaseAPI):
    """商品列表、充值历史和支付校验接口。"""

    def get_recharge_list(self) -> requests.Response:
        """查询充值商品列表。

        来源脚本：
        - `back-end_api/api_recharge_list.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/recharge/list`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/recharge/list",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def get_recharge_history(self) -> requests.Response:
        """查询充值历史。

        来源脚本：
        - `back-end_api/api_recharge_history.py`
        - `back-end_api_needdecrypt/de_api_recharge_history.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/recharge/history`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/recharge/history",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def verify_pay(self, payload: dict[str, Any]) -> requests.Response:
        """支付校验。

        来源脚本：
        - `decrypt_signature.py::pay_verify`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/pay/verify`
        - body： `{signedPayload: AES密文}`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        sorted_payload = sort_map(payload)
        plain_text = json.dumps(sorted_payload, separators=(",", ":"), ensure_ascii=False)
        signed_payload = encrypt_data(plain_text, self.config["security"].get("aes_secret", ""))

        return self.post(
            "/api/pay/verify",
            json={"signedPayload": signed_payload},
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
            signature_data=sorted_payload,
        )

