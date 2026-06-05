"""通用 增删改查 链路测试模板。

该文件保留给后台资源类接口参考，默认跳过。
启用前需要将 `ResourceAPI` 中的 `/api/resource` 替换为真实接口。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code
from core.path_util import DATA_DIR
from core.read_yaml import read_yaml


@pytest.mark.regression
@pytest.mark.skip(reason="Template only. Replace /api/resource paths before enabling.")
def test_resource_crud_flow(resource_api, config, require_real_api):
    """创建、查询、更新、删除的完整链路示例。"""
    # 读取创建和更新使用的数据。
    case_data = read_yaml(DATA_DIR / "resource_cases.yaml")
    code_field = config["assertions"].get("business_code_field", "code")
    success_codes = config["assertions"].get("success_codes", [0, 200])
    resource_id = None

    try:
        # 1. 创建资源，并提取后续链路要使用的 resource_id。
        create_resp = resource_api.create_resource(case_data["create"])
        assert_status_code(create_resp.status_code, 200)
        create_body = resource_api.response_json(create_resp)
        assert_business_success(create_body, code_field, success_codes)
        resource_id = str(create_body["data"]["id"])

        # 2. 查询资源，验证创建后的数据可被读取。
        get_resp = resource_api.get_resource(resource_id)
        assert_status_code(get_resp.status_code, 200)
        assert_business_success(resource_api.response_json(get_resp), code_field, success_codes)

        # 3. 更新资源，验证修改接口可用。
        update_resp = resource_api.update_resource(resource_id, case_data["update"])
        assert_status_code(update_resp.status_code, 200)
        assert_business_success(resource_api.response_json(update_resp), code_field, success_codes)

        # 4. 删除资源，验证清理接口可用。
        delete_resp = resource_api.delete_resource(resource_id)
        assert_status_code(delete_resp.status_code, 200)
        assert_business_success(resource_api.response_json(delete_resp), code_field, success_codes)
    finally:
        if resource_id:
            # 用例失败时也尽量执行清理，避免测试数据污染环境。
            resource_api.delete_resource(resource_id)
