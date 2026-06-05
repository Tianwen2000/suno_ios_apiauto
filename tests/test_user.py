"""用户信息 smoke 测试。

该文件覆盖登录后查询当前用户/设备信息的基础链路。
"""

import pytest

from core.assert_util import assert_status_code


@pytest.mark.user
@pytest.mark.smoke
def test_get_user_info(user_api, require_real_api):
    """查询当前登录用户信息。"""
    # token和签名由 user_api/BaseAPI 自动处理。
    response = user_api.get_user_info()
    assert_status_code(response.status_code, 200)
    body = user_api.response_json(response)
    assert body.get("data") is not None, f"user info should not be empty: {body}"
