"""系统设置 smoke 测试。

该文件覆盖 `/api/setting/info` 这种稳定只读接口。
这类接口适合优先放入 smoke，因为不会创建数据，也不依赖业务 ID。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code


@pytest.mark.setting
@pytest.mark.smoke
def test_get_setting_info(setting_api, config, require_real_api):
    """查询系统设置。"""
    # token和签名由 setting_api/BaseAPI 自动处理。
    response = setting_api.get_setting_info()

    # 第一层断言：HTTP 状态码。
    assert_status_code(response.status_code, 200)

    # 第二层断言：业务 code。
    body = setting_api.response_json(response)
    assert_business_success(
        body,
        config["assertions"].get("business_code_field", "code"),
        config["assertions"].get("success_codes", [0, 1, 200]),
    )

    # 第三层断言：设置接口应返回 data。
    assert body.get("data") is not None, f"setting data should not be empty: {body}"

