"""YAML 配置和测试数据读取工具。

该模块负责：
- 读取普通 YAML 文件。
- 支持 `${ENV_NAME:默认值}` 环境变量占位符。
- 加载当前测试环境对应的配置。
"""

import base64
import json
import os
import re
from pathlib import Path
from typing import Any

import yaml

from core.path_util import CONFIG_DIR


ENV_PATTERN = re.compile(r"\$\{([A-Z0-9_]+)(?::([^}]*))?\}")


def _expand_env(value: Any) -> Any:
    """递归替换 YAML 数据中的环境变量占位符。"""
    if isinstance(value, dict):
        # 字典需要继续递归处理每个配置值。
        return {k: _expand_env(v) for k, v in value.items()}
    if isinstance(value, list):
        # 列表需要继续递归处理每个元素。
        return [_expand_env(item) for item in value]
    if not isinstance(value, str):
        return value

    def replace(match: re.Match[str]) -> str:
        # `${KEY:默认值}` 中 KEY 为环境变量名，冒号后面是默认值。
        key = match.group(1)
        default = match.group(2) or ""
        return os.getenv(key, default)

    return ENV_PATTERN.sub(replace, value)


def read_yaml(file_path: str | Path) -> Any:
    """读取 YAML 文件并完成环境变量替换。"""
    path = Path(file_path)
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    return _expand_env(data)


def load_config(env: str | None = None) -> dict[str, Any]:
    """加载指定环境配置。

    环境优先级：
    1. 命令行传入的 env。
    2. `TEST_ENV` 环境变量。
    3. `config.yaml` 中的 default_env。
    """
    raw = read_yaml(CONFIG_DIR / "config.yaml")
    active_env = env or os.getenv("TEST_ENV") or raw.get("default_env", "test")

    envs = raw.get("envs", {})
    if active_env not in envs:
        # 环境名错误时直接失败，避免请求打到错误环境。
        raise ValueError(f"未知测试环境：{active_env}，可选环境：{list(envs)}")

    config = {
        "env": active_env,
        **envs[active_env],
        "auth": raw.get("auth", {}),
        "device": raw.get("device", {}),
        "security": raw.get("security", {}),
        "assertions": raw.get("assertions", {}),
        "test_data": raw.get("test_data", {}),
    }

    # 兼容旧脚本中的 HMAC secret 变量名和 AES secret 变量名。
    security = config["security"]
    security["hmac_secret"] = security.get("hmac_secret") or os.getenv("HMAC_SECRET", "")
    security["aes_secret"] = security.get("aes_secret") or os.getenv("AES_SECRET", "")

    # 如果已经通过环境变量传入 JWT，但没有配置设备号，则尝试从 token 内容中解析。
    token = config["auth"].get("token", "")
    if token and not config["device"].get("udid"):
        config["device"]["udid"] = _decode_jwt_payload(token).get("udid", "")

    return config


def _decode_jwt_payload(token: str) -> dict[str, Any]:
    """解析 JWT 内容。

    说明：
    - 这里只做非验签解析，用于读取 udid、exp 等非敏感运行信息。
    - 解析失败返回空字典，不影响主流程。
    """
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        decoded = base64.urlsafe_b64decode(payload.encode("utf-8"))
        return json.loads(decoded)
    except Exception:
        return {}
