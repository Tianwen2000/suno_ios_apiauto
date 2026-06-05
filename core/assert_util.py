"""公共断言工具。

该模块封装接口自动化中最常用的断言方式，保证用例断言表达统一。
业务测试用例应优先使用这里的方法，再补充模块自己的关键字段断言。
"""

from typing import Any


def assert_status_code(actual: int, expected: int = 200) -> None:
    """断言 HTTP 状态码。"""
    assert actual == expected, f"期望 HTTP 状态码为 {expected}，实际为 {actual}"


def assert_json_field(data: dict[str, Any], field: str, expected: Any) -> None:
    """断言 JSON 顶层字段等于期望值。"""
    actual = data.get(field)
    assert actual == expected, f"期望字段 {field}={expected}，实际为 {actual}"


def assert_business_success(
    data: dict[str, Any],
    code_field: str = "code",
    success_codes: list[int] | None = None,
) -> None:
    """断言业务响应成功。

    说明：
    - 不同后端项目的成功business code可能不同。
    - 成功business code从 `config.yaml` 的 assertions.success_codes 获取。
    """
    success_codes = success_codes or [0, 200]
    actual = data.get(code_field)
    assert actual in success_codes, (
        f"期望字段 {code_field} 属于 {success_codes}，实际为 {actual}，响应内容={data}"
    )


def assert_contains_keys(data: dict[str, Any], keys: list[str]) -> None:
    """断言响应 JSON 包含指定字段。"""
    missing = [key for key in keys if key not in data]
    assert not missing, f"响应缺少字段：{missing}，响应内容={data}"
