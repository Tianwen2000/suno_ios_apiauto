"""Suno 接口签名和 AES 加解密工具。

该模块承接原散脚本中的签名、加密、解密能力，供基础请求类和设备/支付接口复用。
"""

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any


def sort_map(data: dict[str, Any] | None) -> dict[str, Any]:
    """按字段名字母序排序参数，用于生成稳定签名串。"""
    return dict(sorted((data or {}).items(), key=lambda item: item[0]))


def to_compact_json(data: dict[str, Any] | None) -> str:
    """将参数转成无空格 JSON 字符串。"""
    sorted_data = sort_map(data)
    text = json.dumps(sorted_data, separators=(",", ":"), ensure_ascii=False)
    return "" if len(text) <= 4 else text


def string_to_base64(value: str) -> str:
    """将普通字符串编码为 Base64 字符串。"""
    return base64.b64encode(value.encode("utf-8")).decode("utf-8")


def make_signature(data_map: dict[str, Any] | None, timestamp_ms: int, hmac_secret: str) -> str:
    """生成 Client-Signature。"""
    if not hmac_secret:
        raise ValueError("签名接口缺少 hmac_secret 配置。")

    # 后端签名要求：HMAC secret 由配置密钥和当前 timestamp 拼接而成。
    json_string = to_compact_json(data_map)
    hmac_key = (hmac_secret + str(timestamp_ms)).encode("utf-8")
    digest = hmac.new(hmac_key, json_string.encode("utf-8"), hashlib.sha256).hexdigest()
    return string_to_base64(f"{timestamp_ms}.{digest}")


def get_sign_headers(
    data_map: dict[str, Any] | None,
    *,
    hmac_secret: str,
    jwt_token: str = "",
    udid: str = "",
    version: str = "1.7.3",
    extra_headers: dict[str, str] | None = None,
    differ_time: int = 0,
) -> dict[str, str]:
    """生成带签名、设备号和版本号的 headers。"""
    timestamp_ms = int(time.time() * 1000) + differ_time
    headers = {
        "Client-Version": version,
        "Client-UDID": udid,
        "Client-Signature": make_signature(data_map, timestamp_ms, hmac_secret),
    }
    if jwt_token:
        # 有 token 时自动附加认证 headers。
        headers["Authorization"] = f"Bearer {jwt_token}"
    if extra_headers:
        headers.update(extra_headers)
    return headers


def _aes_key(secret_key: str) -> bytes:
    """将配置中的 AES 密钥规范化为 32 字节密钥。"""
    if not secret_key:
        raise ValueError("加密接口缺少 aes_secret 配置。")
    return secret_key.ljust(32, "0")[:32].encode("utf-8")


def encrypt_data(plain_text: str, secret_key: str) -> str:
    """AES-CBC 加密。

    加密格式与原脚本保持一致：
    `base64(iv + b"::" + ciphertext)`。
    """
    try:
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives import padding as sym_padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    except ImportError as exc:
        raise ImportError("缺少 cryptography 依赖，请先执行：pip install -r requirements.txt") from exc

    # 加解密依赖只在真实加解密时导入，避免未安装依赖时影响 pytest 收集。
    key = _aes_key(secret_key)
    iv = os.urandom(16)

    padder = sym_padding.PKCS7(128).padder()
    padded_data = padder.update(plain_text.encode("utf-8")) + padder.finalize()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_data) + encryptor.finalize()
    return base64.b64encode(iv + b"::" + ciphertext).decode("utf-8")


def decrypt_data(encrypted_data: str, secret_key: str) -> str:
    """AES-CBC 解密。"""
    try:
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives import padding as sym_padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    except ImportError as exc:
        raise ImportError("缺少 cryptography 依赖，请先执行：pip install -r requirements.txt") from exc

    # 解密格式与加密方法保持一致，前 16 字节是初始向量，中间 2 字节是分隔符。
    key = _aes_key(secret_key)
    decoded = base64.b64decode(encrypted_data)
    iv = decoded[:16]
    ciphertext = decoded[18:]

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = sym_padding.PKCS7(128).unpadder()
    data = unpadder.update(padded_data) + unpadder.finalize()
    return data.decode("utf-8")
