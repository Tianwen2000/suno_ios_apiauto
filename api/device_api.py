"""设备相关接口封装。

本模块承接原 `api_device_verify.py`、`api_device_info.py`、
`api_device_gift.py` 以及 needdecrypt/relogin_refresh 目录里的设备脚本。
"""

import json
from typing import Any

import requests

from api.base_api import BaseAPI
from core.report_context import update_last_api_call_msg
from core.signature_util import encrypt_data, get_sign_headers, sort_map


class DeviceAPI(BaseAPI):
    """设备校验、设备信息和设备奖励接口。"""

    def verify_device(self, force: bool = False) -> dict[str, Any]:
        """设备校验并返回解密后的response body。

        来源脚本：
        - `back-end_api/api_device_verify.py`
        - `back-end_api_needdecrypt/de_api_device_verify.py`
        - `relogin_refresh/de_api_device_verify.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/device/verify`
        - body： `{signedPayload: AES密文}`
        - response body： AES 加密字符串，需要解密
        """
        device = self.config["device"]
        payload = {
            "originalTransactionId": device.get("original_transaction_id", ""),
            "udid": device.get("udid", ""),
            "platform": device.get("platform", "18.0"),
            "version": device.get("version", "1.7.3"),
            "model": device.get("model", "iPhone16,1"),
            "ads_token": "",
            "force": force or bool(device.get("original_transaction_id")),
        }
        sorted_payload = sort_map(payload)
        plain_text = json.dumps(sorted_payload, separators=(",", ":"), ensure_ascii=False)
        signed_payload = encrypt_data(plain_text, self.config["security"].get("aes_secret", ""))

        headers = get_sign_headers(
            data_map=sorted_payload,
            hmac_secret=self.config["security"].get("hmac_secret", ""),
            udid=device.get("udid", ""),
            version=device.get("version", "1.7.3"),
            extra_headers={"Content-Type": "application/json"},
        )

        response = self.post(
            "/api/device/verify",
            json={"signedPayload": signed_payload},
            headers=headers,
            need_auth=False,
        )
        result = self.response_json(response, decrypt=True)
        update_last_api_call_msg(str(result.get("msg", "")))
        return result

    def get_authorization(self) -> str:
        """从设备校验响应中提取 JWT。

        说明：
        - `TokenManager` 使用该方法作为 refresh_func。
        - 后续需要token 的接口会自动复用这里获取到的 authorization。
        """
        result = self.verify_device()
        return result["data"]["authorization"]

    def get_device_info(self) -> requests.Response:
        """查询设备/用户信息。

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

    def send_device_gift(self, gift_type: str, value: str) -> requests.Response:
        """领取或提交设备奖励。

        来源脚本：
        - `back-end_api/api_device_gift.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/device/gift`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {
            "type": gift_type,
            "value": value,
        }
        return self.post(
            "/api/device/gift",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )
