"""HTTP 基础请求封装。

所有业务 API 类都应继承 `BaseAPI`，统一处理请求发送、日志、token、
签名、异常和 JSON 解析。测试用例层不直接调用 `requests`。
"""

import json as jsonlib
from typing import Any
from urllib.parse import urljoin

import requests

from core.logger import logger
from core.read_yaml import load_config
from core.report_context import record_api_call
from core.signature_util import decrypt_data, get_sign_headers
from core.token_util import TokenManager


class BaseAPI:
    """接口请求基础类。"""

    def __init__(
        self,
        config: dict[str, Any] | None = None,
        token_manager: TokenManager | None = None,
    ) -> None:
        """初始化请求客户端。

        参数说明：
        - config：当前环境配置。
        - token_manager：统一 token 管理器。
        """
        self.config = config or load_config()
        self.base_url = self.config["base_url"].rstrip("/") + "/"
        self.timeout = int(self.config.get("timeout", 15))
        self.verify_ssl = bool(self.config.get("verify_ssl", True))
        self.default_headers = self.config.get("default_headers", {}) or {}
        self.session = requests.Session()
        self.token_manager = token_manager

    def request(
        self,
        method: str,
        path: str,
        *,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: Any = None,
        files: dict[str, Any] | None = None,
        timeout: int | float | None = None,
        need_auth: bool = True,
        need_sign: bool = False,
        signature_data: dict[str, Any] | None = None,
        retry_on_401: bool = True,
        **kwargs: Any,
    ) -> requests.Response:
        """发送 HTTP 请求。

        该方法是所有 GET/POST/PUT/DELETE 的统一入口，负责：
        - 拼接 base_url 和 path。
        - 合并 default headers 和业务 headers。
        - 自动添加 token。
        - 根据 need_sign 生成 Client-Signature。
        - 响应状态码为 401 时刷新 token 并重试一次。
        """
        url = urljoin(self.base_url, path.lstrip("/"))
        request_headers = dict(self.default_headers)
        if headers:
            request_headers.update(headers)

        token = ""
        if need_auth and self.token_manager:
            token = self.token_manager.get_token()

        if need_sign:
            sign_source = signature_data
            if sign_source is None:
                if isinstance(json, dict):
                    sign_source = json
                elif isinstance(params, dict):
                    sign_source = params
                elif isinstance(data, dict):
                    sign_source = data
                else:
                    sign_source = {}
            request_headers = self._build_sign_headers(sign_source, request_headers, token)
        elif token:
            request_headers.setdefault("Authorization", f"Bearer {token}")

        response = self._send(
            method=method,
            url=url,
            headers=request_headers,
            params=params,
            json=json,
            data=data,
            files=files,
            timeout=timeout or self.timeout,
            **kwargs,
        )

        if (
            retry_on_401
            and need_auth
            and self.token_manager
            and response.status_code == 401
        ):
            logger.info("token 可能已经失效，正在刷新 token 并重试一次。")
            self.token_manager.get_token(force_refresh=True)
            return self.request(
                method,
                path,
                headers=headers,
                params=params,
                json=json,
                data=data,
                files=files,
                timeout=timeout,
                need_auth=need_auth,
                need_sign=need_sign,
                signature_data=signature_data,
                retry_on_401=False,
                **kwargs,
            )

        return response

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        """发送 GET 请求。"""
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        """发送 POST 请求。"""
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        """发送 PUT 请求。"""
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        """发送 DELETE 请求。"""
        return self.request("DELETE", path, **kwargs)

    def response_json(self, response: requests.Response, decrypt: bool = False) -> Any:
        """将响应解析为字典或列表。

        参数说明：
        - decrypt=True 时先使用 AES 解密 response body，再解析 JSON。
        """
        text = response.text
        if decrypt:
            text = decrypt_data(text, self.config["security"].get("aes_secret", ""))
        return jsonlib.loads(text) if text else {}

    def _build_sign_headers(
        self,
        data_map: dict[str, Any],
        extra_headers: dict[str, str],
        token: str,
    ) -> dict[str, str]:
        """构造带 Client-Signature 的 headers。"""
        return get_sign_headers(
            data_map=data_map,
            hmac_secret=self.config["security"].get("hmac_secret", ""),
            jwt_token=token,
            udid=self.config["device"].get("udid", ""),
            version=self.config["device"].get("version", "1.7.3"),
            extra_headers=extra_headers,
        )

    def _send(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        """实际调用 `requests` 并记录请求和响应日志。"""
        logger.info(
            "REQ %s %s headers=%s params=%s json=%s data=%s files=%s",
            method.upper(),
            url,
            kwargs.get("headers", {}),
            kwargs.get("params"),
            self._format_log_value(kwargs.get("json")),
            self._format_log_value(kwargs.get("data")),
            bool(kwargs.get("files")),
        )
        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                verify=self.verify_ssl,
                **kwargs,
            )
            record_api_call(
                method=method,
                url=url,
                status=response.status_code,
                elapsed_ms=response.elapsed.total_seconds() * 1000,
                response_msg=self._extract_response_msg(response),
            )
            logger.info(
                "RESP %s %s status=%s body=%s",
                method.upper(),
                url,
                response.status_code,
                response.text,
            )
            return response
        except requests.RequestException as exc:
            record_api_call(
                method=method,
                url=url,
                status="异常",
                error=str(exc),
            )
            logger.error("HTTP 请求失败：%s %s 错误=%s", method.upper(), url, exc)
            raise

    @staticmethod
    def _format_log_value(value: Any) -> str:
        """生成日志用的原始 body 文本。"""
        if value is None:
            return ""
        try:
            return jsonlib.dumps(value, ensure_ascii=False)
        except TypeError:
            return str(value)

    @staticmethod
    def _extract_response_msg(response: requests.Response) -> str:
        """从普通 JSON response 中提取 msg 字段。"""
        try:
            body = response.json()
        except ValueError:
            return ""

        if not isinstance(body, dict):
            return ""

        msg = body.get("msg")
        return "" if msg is None else str(msg)
