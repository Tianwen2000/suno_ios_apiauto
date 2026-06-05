"""文件上传相关接口封装。"""

from pathlib import Path
from typing import Any

import requests

from api.base_api import BaseAPI


class UploadAPI(BaseAPI):
    """审核上传、反馈上传和人声分离输入上传接口。"""

    def upload_audit(
        self,
        file_path: str | Path,
        filename: str | None = None,
        content_type: str = "application/octet-stream",
        data: dict[str, Any] | None = None,
    ) -> requests.Response:
        """上传文件并进行审核。

        来源脚本：
        - `back-end_api/api_upload_audit.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/upload/audit`
        - 认证方式： 需要token
        - 签名要求： 默认不签名，原脚本为 multipart/form-data
        """
        return self._post_file(
            path="/api/upload/audit",
            file_path=file_path,
            filename=filename,
            content_type=content_type,
            data=data,
        )

    def upload_send(
        self,
        file_path: str | Path,
        filename: str | None = None,
        content_type: str = "application/octet-stream",
        data: dict[str, Any] | None = None,
    ) -> requests.Response:
        """上传反馈或通用文件。

        来源脚本：
        - `back-end_api/api_feedback_send.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/upload/send`
        - 认证方式： 需要token
        - 签名要求： 默认不签名，原脚本为 multipart/form-data
        """
        return self._post_file(
            path="/api/upload/send",
            file_path=file_path,
            filename=filename,
            content_type=content_type,
            data=data,
        )

    def upload_voice_separate_input(
        self,
        file_path: str | Path,
        filename: str | None = None,
        content_type: str = "application/octet-stream",
        data: dict[str, Any] | None = None,
    ) -> requests.Response:
        """上传人声分离输入文件。

        来源脚本：
        - `back-end_api/api_upload_voice_separate_input.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/upload/voice/separate/input`
        - 认证方式： 需要token
        - 签名要求： 默认不签名，原脚本为 multipart/form-data
        """
        return self._post_file(
            path="/api/upload/voice/separate/input",
            file_path=file_path,
            filename=filename,
            content_type=content_type,
            data=data,
        )

    def _post_file(
        self,
        path: str,
        file_path: str | Path,
        filename: str | None,
        content_type: str,
        data: dict[str, Any] | None,
    ) -> requests.Response:
        """发送表单文件请求。

        说明：
        - 请求库在请求完成前需要保持文件句柄打开。
        - 因此文件打开和请求发送放在同一个 with 块中。
        """
        local_file = Path(file_path)
        upload_name = filename or local_file.name

        with local_file.open("rb") as file_obj:
            files = {
                "file": (upload_name, file_obj, content_type),
            }
            return self.post(
                path,
                data=data or {},
                files=files,
                need_auth=True,
                need_sign=False,
            )
