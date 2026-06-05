"""全接口数据驱动用例。

该文件统一读取 `data/all_api_cases.yaml`，按接口清单批量执行已迁移 API。
用例层不直接调用 requests，只根据数据文件选择 API fixture 和 API method。
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import requests

from core.assert_util import assert_business_success
from core.path_util import DATA_DIR
from core.read_yaml import read_yaml


# 读取全接口清单；每条 case 对应一个已封装的 API method。
ALL_API_CASES = read_yaml(DATA_DIR / "all_api_cases.yaml")

# 支持 `${config:a.b.c}` 和临时上传文件占位符。
CONFIG_PLACEHOLDER = re.compile(r"^\$\{config:([^}]+)\}$")
TMP_UPLOAD_FILE = "${tmp_upload_file}"
TMP_IMAGE_FILE = "${tmp_image_file}"
TMP_MP3_FILE = "${tmp_mp3_file}"


@pytest.mark.all_api
@pytest.mark.regression
@pytest.mark.parametrize("case", ALL_API_CASES, ids=lambda case: case["case_id"])
def test_all_api_cases(
    request: pytest.FixtureRequest,
    config: dict[str, Any],
    require_real_api: None,
    tmp_path: Path,
    case: dict[str, Any],
    repeat_index: int,
) -> None:
    """按数据文件执行单接口用例。

    参数说明：
    - request：用于按字符串动态获取 API fixture。
    - config：当前环境配置。
    - require_real_api：控制真实请求开关。
    - tmp_path：上传类用例需要临时测试文件。
    - case：当前接口用例数据。
    - repeat_index：由 --repeat 控制的重复执行序号。
    """
    _skip_if_case_disabled(case)
    _skip_if_risky_without_permission(request, case)
    _skip_if_required_config_missing(config, case)

    # api 字段决定使用哪个 API fixture，例如 music -> music_api。
    api_obj = request.getfixturevalue(f"{case['api']}_api")
    api_method = getattr(api_obj, case["method"])

    # kwargs 支持从 config/test_data 读取业务 ID，也支持生成临时上传文件。
    raw_kwargs = case.get("kwargs", {}) or {}
    resolved_kwargs = _resolve_value(raw_kwargs, config, tmp_path)

    # repeat_index 不参与业务逻辑，只用于让 pytest 能把同一个 case 参数化执行多次。
    assert repeat_index >= 1
    result = api_method(**resolved_kwargs)

    _assert_case_result(result, case.get("expected", {}), config)


def _skip_if_case_disabled(case: dict[str, Any]) -> None:
    """根据 enabled 字段跳过未启用用例。"""
    if case.get("enabled", True):
        return

    reason = case.get("disabled_reason", "该接口用例暂未启用。")
    pytest.skip(reason)


def _skip_if_risky_without_permission(
    request: pytest.FixtureRequest,
    case: dict[str, Any],
) -> None:
    """保留风险字段但不再默认跳过风险接口。

    说明：
    - 当前项目需要全接口默认执行，所以 `risk` 只作为报告和维护标识。
    - `--include-risky` 参数保留兼容旧命令，但不再控制是否跳过。
    """
    _ = request
    _ = case


def _skip_if_required_config_missing(
    config: dict[str, Any],
    case: dict[str, Any],
) -> None:
    """检查当前 case 依赖的 config 字段是否已配置。"""
    missing_fields = []
    for field_path in case.get("required_config", []) or []:
        value = _get_nested_value(config, field_path)
        if _is_missing(value):
            missing_fields.append(field_path)

    if missing_fields:
        pytest.skip(f"缺少测试数据配置：{missing_fields}")


def _resolve_value(value: Any, config: dict[str, Any], tmp_path: Path) -> Any:
    """递归解析测试数据里的占位符。"""
    if isinstance(value, dict):
        return {key: _resolve_value(item, config, tmp_path) for key, item in value.items()}

    if isinstance(value, list):
        return [_resolve_value(item, config, tmp_path) for item in value]

    if not isinstance(value, str):
        return value

    config_match = CONFIG_PLACEHOLDER.match(value)
    if config_match:
        # 整个字符串都是 config 占位符时，保留原始数据类型，例如 int、dict。
        return _get_nested_value(config, config_match.group(1))

    if value == TMP_UPLOAD_FILE:
        # 通用上传接口自测使用小文本文件，避免依赖本地固定文件路径。
        upload_file = tmp_path / "api_auto_upload.txt"
        upload_file.write_text("api automation upload file", encoding="utf-8")
        return upload_file

    if value == TMP_IMAGE_FILE:
        # 图片上传接口使用极小 JPEG 文件，满足后端文件类型校验。
        image_file = tmp_path / "api_auto_upload.jpg"
        image_file.write_bytes(
            b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00\x01\x00\x01\x00\x00"
            b"\xff\xdb\x00C\x00" + b"\x00" * 64 + b"\xff\xd9"
        )
        return image_file

    if value == TMP_MP3_FILE:
        # 音频上传接口使用带 ID3 头的极小 MP3 占位文件。
        mp3_file = tmp_path / "api_auto_voice_input.mp3"
        mp3_file.write_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x0fapi automation")
        return mp3_file

    return value


def _get_nested_value(data: dict[str, Any], field_path: str) -> Any:
    """按点号路径读取嵌套字典值。"""
    current: Any = data
    for key in field_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _is_missing(value: Any) -> bool:
    """判断配置值是否为空。"""
    return value is None or value == "" or value == [] or value == {}


def _assert_case_result(
    result: requests.Response | dict[str, Any],
    expected: dict[str, Any],
    config: dict[str, Any],
) -> None:
    """根据 expected 节点统一断言接口结果。"""
    if isinstance(result, dict):
        _assert_body(result, expected, config)
        return

    assert isinstance(result, requests.Response), f"API 返回类型不支持：{type(result)}"
    _assert_http_status(result.status_code, expected.get("http_status", [200]))

    if expected.get("json", True) is False:
        # 静态资源或非 JSON response 只校验 HTTP 状态码。
        return

    body = _safe_response_json(result)
    if body is None:
        assert not _needs_body_assertion(expected), f"响应不是 JSON，无法执行 body 断言：{result.text}"
        return

    _assert_body(body, expected, config)


def _assert_http_status(actual: int, expected_status: int | list[int]) -> None:
    """断言 HTTP 状态码属于期望列表。"""
    expected_list = expected_status if isinstance(expected_status, list) else [expected_status]
    assert actual in expected_list, f"期望 HTTP 状态码属于 {expected_list}，实际为 {actual}"


def _safe_response_json(response: requests.Response) -> dict[str, Any] | list[Any] | None:
    """安全解析 JSON 响应，解析失败返回 None。"""
    try:
        return response.json()
    except ValueError:
        return None


def _needs_body_assertion(expected: dict[str, Any]) -> bool:
    """判断当前用例是否需要 body 级断言。"""
    return any(
        key in expected
        for key in ["success", "data_required", "contains_keys", "msg_equals", "msg_contains"]
    )


def _assert_body(
    body: dict[str, Any] | list[Any],
    expected: dict[str, Any],
    config: dict[str, Any],
) -> None:
    """统一执行 response body 断言。"""
    assert isinstance(body, dict), f"当前断言只支持 dict 类型 body，实际为：{body}"

    code_field = config["assertions"].get("business_code_field", "code")
    success_codes = config["assertions"].get("success_codes", [0, 1, 200])

    if expected.get("success") is True:
        assert_business_success(body, code_field, success_codes)

    if expected.get("success") is False:
        actual_code = body.get(code_field)
        assert actual_code not in success_codes, f"期望业务失败，实际响应为：{body}"

    if expected.get("data_required"):
        assert body.get("data") is not None, f"期望 data 不为空，实际响应为：{body}"

    if "msg_equals" in expected:
        actual_msg = str(body.get("msg", ""))
        expected_msg = str(expected["msg_equals"])
        assert actual_msg == expected_msg, (
            f"期望 msg 等于 {expected_msg}，实际为 {actual_msg}，响应内容={body}"
        )

    if "msg_contains" in expected:
        actual_msg = str(body.get("msg", ""))
        expected_msg = str(expected["msg_contains"])
        assert expected_msg in actual_msg, (
            f"期望 msg 包含 {expected_msg}，实际为 {actual_msg}，响应内容={body}"
        )

    contains_keys = expected.get("contains_keys", []) or []
    missing_keys = [key for key in contains_keys if key not in body]
    assert not missing_keys, f"响应缺少字段：{missing_keys}，实际响应为：{body}"
