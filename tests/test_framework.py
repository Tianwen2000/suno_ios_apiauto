"""框架基础自检用例。

该文件不请求真实后端，只检查项目最基础的配置和数据文件是否存在。
这样在没有任何接口环境变量的情况下，也可以通过 pytest 验证项目结构可用。
"""

from core.path_util import DATA_DIR
from core.read_yaml import load_config


def test_config_can_load():
    """校验 test 环境配置可以正常读取。"""
    # 固定读取 test 环境，避免受本机 TEST_ENV 环境变量影响。
    config = load_config("test")

    assert config["base_url"], "基础地址不能为空"
    assert "auth" in config
    assert "device" in config
    assert "security" in config


def test_main_data_files_exist():
    """校验当前保留的核心数据文件存在。"""
    # 只检查最核心的示例数据文件，保持自检简单。
    expected_files = [
        "content_cases.yaml",
        "login_cases.csv",
        "music_generate_cases.yaml",
        "resource_cases.yaml",
    ]

    missing_files = [file_name for file_name in expected_files if not (DATA_DIR / file_name).exists()]
    assert not missing_files, f"缺少测试数据文件：{missing_files}"
