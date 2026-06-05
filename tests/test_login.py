"""登录模块测试用例。

该文件演示 CSV 数据驱动的登录接口测试。
Suno App 主链路使用设备校验获取 JWT，因此只有配置为 password_login 时才执行。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code
from core.path_util import DATA_DIR
from core.read_csv import read_csv


LOGIN_CASES = read_csv(DATA_DIR / "login_cases.csv")


@pytest.mark.login
@pytest.mark.smoke
@pytest.mark.parametrize("case", LOGIN_CASES, ids=lambda case: case["case_id"])
def test_login_cases(login_api, config, require_real_api, case):
    """按 CSV 数据逐条执行登录接口测试。"""
    # 当前项目默认 auth.mode=device_verify，普通账号密码登录仅作为后台接口模板。
    if config["auth"].get("mode") != "password_login":
        pytest.skip("config auth.mode is not password_login")

    # 支持在 CSV 中使用配置占位符，避免账号密码写死在测试数据里。
    username = case["username"].replace("${config_username}", config["auth"].get("username", ""))
    password = case["password"].replace("${config_password}", config["auth"].get("password", ""))
    response = login_api.login(username, password)

    assert_status_code(response.status_code, int(case["expected_http_status"]))
    body = login_api.response_json(response)

    success_codes = config["assertions"].get("success_codes", [0, 200])
    code_field = config["assertions"].get("business_code_field", "code")
    expected_success = case["expected_success"].lower() == "true"

    if expected_success:
        # 正向用例必须同时满足 HTTP 成功和业务 code 成功。
        assert_business_success(body, code_field, success_codes)
        assert body.get("data") is not None, f"login data should not be empty: {body}"
    else:
        # 异常用例要求业务 code 不在成功码列表中。
        assert body.get(code_field) not in success_codes, f"case should fail: {body}"
