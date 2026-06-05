"""消息通知相关接口封装。"""

import requests

from api.base_api import BaseAPI


class NotificationAPI(BaseAPI):
    """消息发送接口。"""

    def send_token_message(
        self,
        chat_id: str,
        text: str,
        parse_mode: str = "MarkdownV2",
    ) -> requests.Response:
        """发送 token 消息。

        来源脚本：
        - `back-end_api/token_sendmessage.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/token/sendMessage`
        - 认证方式： 原脚本带token
        - 签名要求： 默认不签名
        """
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
        }
        return self.post(
            "/token/sendMessage",
            json=payload,
            headers={"Content-Type": "application/json; charset=utf-8"},
            need_auth=True,
            need_sign=False,
        )
