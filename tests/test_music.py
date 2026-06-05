"""音乐生成 smoke 测试。

该文件覆盖 `/api/music/generate` 的基础数据驱动用例。
更多音乐模块接口用例位于 `test_music_extended.py`。
"""

import pytest

from core.assert_util import assert_business_success, assert_status_code
from core.path_util import DATA_DIR
from core.read_yaml import read_yaml


MUSIC_CASES = read_yaml(DATA_DIR / "music_generate_cases.yaml")


@pytest.mark.music
@pytest.mark.smoke
@pytest.mark.parametrize("case", MUSIC_CASES, ids=lambda case: case["case_id"])
def test_generate_music_cases(music_api, config, require_real_api, case):
    """按 YAML 数据执行音乐灵感创作用例。"""
    # input 节点只保留业务参数，认证、签名和环境配置由框架统一处理。
    input_data = case["input"]
    response = music_api.generate_music(
        prompt=input_data["prompt"],
        vocal_gender=input_data["vocal_gender"],
        model=input_data["model"],
    )

    assert_status_code(response.status_code, int(case["expected"]["http_status"]))
    body = music_api.response_json(response)

    success_codes = config["assertions"].get("success_codes", [0, 200])
    code_field = config["assertions"].get("business_code_field", "code")

    if case["expected"]["success"]:
        # 成功用例要求业务 code 命中成功码，并返回 data。
        assert_business_success(body, code_field, success_codes)
        assert body.get("data") is not None, f"data should not be empty: {body}"
    else:
        # 异常用例要求业务 code 不属于成功码。
        assert body.get(code_field) not in success_codes, f"case should fail: {body}"
