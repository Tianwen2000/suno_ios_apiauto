"""充值模块 smoke 测试。

该文件先覆盖稳定只读接口：充值商品列表、充值历史。
支付校验会涉及真实支付凭证，暂时不放入这里。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code


@pytest.mark.recharge
@pytest.mark.smoke
def test_get_recharge_list(recharge_api, config, require_real_api):
    """查询充值商品列表。"""
    # 商品列表是低风险只读接口，适合优先加入 smoke。
    response = recharge_api.get_recharge_list()

    assert_status_code(response.status_code, 200)

    body = recharge_api.response_json(response)
    assert_business_success(
        body,
        config["assertions"].get("business_code_field", "code"),
        config["assertions"].get("success_codes", [0, 1, 200]),
    )
    assert body.get("data") is not None, f"recharge list data should not be empty: {body}"


@pytest.mark.recharge
@pytest.mark.regression
def test_get_recharge_history(recharge_api, config, require_real_api):
    """查询充值历史。"""
    # 历史记录可能为空，所以只校验接口成功，不强制 data 非空。
    response = recharge_api.get_recharge_history()

    assert_status_code(response.status_code, 200)

    body = recharge_api.response_json(response)
    assert_business_success(
        body,
        config["assertions"].get("business_code_field", "code"),
        config["assertions"].get("success_codes", [0, 1, 200]),
    )
