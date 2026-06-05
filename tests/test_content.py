"""内容展示模块测试用例。

该文件覆盖热门分类、热门列表、场景主题和创意空间灵感等查询接口。
测试数据来自 `data/content_cases.yaml`。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code
from core.path_util import DATA_DIR
from core.read_yaml import read_yaml


# 模块级读取测试数据，pytest 收集时会将每条用例数据参数化为独立用例。
CONTENT_CASES = read_yaml(DATA_DIR / "content_cases.yaml")


@pytest.mark.content
@pytest.mark.regression
@pytest.mark.parametrize("case", CONTENT_CASES, ids=lambda case: case["case_id"])
def test_content_apis(content_api, config, require_real_api, case):
    """按数据文件执行内容展示类接口测试。"""
    # 方法字段对应 ContentAPI 中的方法名。
    api_method = getattr(content_api, case["method"])
    response = api_method(**case.get("kwargs", {}))

    # 先断言 HTTP 状态码，再断言业务成功码。
    expected = case["expected"]
    assert_status_code(response.status_code, expected["http_status"])

    body = content_api.response_json(response)
    assert_business_success(
        body,
        config["assertions"].get("business_code_field", "code"),
        config["assertions"].get("success_codes", [0, 1, 200]),
    )

    if expected.get("data_required", False):
        # 查询类接口通常需要校验 response data 非空。
        assert body.get("data") is not None, f"response data 不能为空：{body}"
