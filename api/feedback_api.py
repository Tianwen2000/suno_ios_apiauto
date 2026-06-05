"""意见反馈相关接口封装。

本文件只维护 `/api/feedback/*` 相关业务接口。
测试用例层不直接写请求体和 URL，而是通过这里的业务方法调用后端。
"""

import requests

from api.base_api import BaseAPI


class FeedbackAPI(BaseAPI):
    """意见反馈接口。"""

    def send_feedback(
        self,
        content: str,
        contact: str = "",
        images: list[str] | None = None,
    ) -> requests.Response:
        """提交意见反馈。

        来源脚本：
        - `decrypt_signature.py::send_feedback`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/feedback/send`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        # openapi 文档要求字段为 udid/mail/content/imgs/videos/logs。
        # 原散脚本中的 contact/images 字段当前环境会返回“参数错误”。
        payload = {
            "udid": self.config["device"].get("udid", ""),
            "mail": contact,
            "content": content,
            "imgs": ",".join(images or []),
            "videos": [],
            "logs": [],
        }
        return self.post(
            "/api/feedback/send",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )
